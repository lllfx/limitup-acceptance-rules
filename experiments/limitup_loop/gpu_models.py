"""GPU backends authorized before the first generalization fit (GPU amendment).

LightGBM remains version 4.6.0 with its ordinary CUDA learner. The MLP is an explicit
PyTorch implementation, not a claim of bitwise equivalence to sklearn's MLP.
GPU jobs fail closed if their GPU backend is unavailable; there is no CPU fallback.
"""
import contextlib
import fcntl
import os
import threading
from pathlib import Path

import numpy as np

_LGBM_SKLEARN_LOCK = threading.Lock()

LGBM_CONFIG = dict(implementation='lightgbm_cuda_float_v1', version='4.6.0', device_type='cuda',
                   n_estimators=200, learning_rate=0.05, num_leaves=15, min_child_samples=50,
                   reg_lambda=1.0, colsample_bytree=0.8, n_jobs=1, force_col_wise=True,
                   use_quantized_grad=False)
MLP_CONFIG = dict(implementation='pytorch_cuda_v1', hidden=[64,32], activation='relu',
                  epochs=20, batch_size=512, alpha=1e-3, learning_rate=1e-3,
                  optimizer='Adam', betas=[0.9,0.999], eps=1e-8, dtype='float32',
                  loss='BCEWithLogits + alpha/(2*batch_size)*sum(weight**2)',
                  initialization='xavier_uniform_weights_and_same_bound_uniform_bias',
                  shuffle=True, early_stopping=False, deterministic_algorithms=True,
                  allow_tf32=False, cuda_graph=True)


def backend_spec(model):
    return LGBM_CONFIG.copy() if model=='lgbm' else MLP_CONFIG.copy() if model=='mlp' else None


def device_index(seed, model='lgbm', root='R1'):
    # Fixed physical-device affinity is also used by audit and transfer fits.
    # GPUs 5--7 are reserved for another user. Share only the permitted pool.
    choices = {('lgbm','R1'):(0,1), ('lgbm','R2'):(2,3),
               ('mlp','R1'):(0,1,2,3,4), ('mlp','R2'):(0,1,2,3,4)}[(model,root or 'R1')]
    physical = choices[int(seed)%len(choices)]
    visible=os.environ.get('CUDA_VISIBLE_DEVICES','').split(',')
    if visible==['']:
        return physical
    if str(physical) not in visible:
        raise RuntimeError('Registered physical GPU %d is not visible'%physical)
    return visible.index(str(physical))


@contextlib.contextmanager
def gpu_slot(index):
    # Resource-only serialization: two workers never train on the same physical
    # GPU simultaneously. Each seed keeps the same logical-device assignment.
    visible=os.environ.get('CUDA_VISIBLE_DEVICES','').split(',')
    physical=visible[index] if visible!=[''] and index<len(visible) else str(index)
    directory=Path(os.environ.get('RECAP_GPU_LOCK_DIR','/tmp/recap_gpu_training_locks'))
    directory.mkdir(parents=True,exist_ok=True)
    with (directory/('gpu_'+physical.replace('/','_')+'.lock')).open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f,fcntl.LOCK_UN)


def fit_lgbm(Xtr,y,Xte,seed,root="R1"):
    import lightgbm
    if lightgbm.__version__!=LGBM_CONFIG['version']:
        raise RuntimeError('Registered LightGBM GPU version is '+LGBM_CONFIG['version'])
    index=device_index(seed,"lgbm",root)
    params={k:v for k,v in LGBM_CONFIG.items() if k not in ('implementation','version')}
    params.update(random_state=seed,gpu_device_id=index,verbose=-1)
    # sklearn constructs its Dataset lazily inside train(). That CPU work must
    # not reserve a GPU. Keep the estimator and native trainer unchanged; only
    # materialize that same Dataset before acquiring the per-device slot.
    import lightgbm.sklearn as sklearn_api
    with _LGBM_SKLEARN_LOCK:
        original_train = sklearn_api.train
        def train_when_ready(*args, **kwargs):
            dataset = kwargs.get('train_set', args[1] if len(args)>1 else None)
            dataset.construct()
            with gpu_slot(index):
                return original_train(*args, **kwargs)
        sklearn_api.train = train_when_ready
        try:
            m=lightgbm.LGBMClassifier(**params)
            return m.fit(Xtr,y).predict_proba(Xte)[:,1]
        finally:
            sklearn_api.train = original_train


def fit_mlp(A,y,B,seed,root="R1",capture_graph=True):
    # A/B already use training-only winsorization/imputation/standardization.
    os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError('Registered PyTorch MLP requires CUDA; CPU fallback forbidden')
    index=device_index(seed,"mlp",root)
    device=torch.device('cuda',index)
    with gpu_slot(index), torch.cuda.device(device):
        torch.use_deterministic_algorithms(True)
        torch.backends.cudnn.benchmark=False
        torch.backends.cudnn.allow_tf32=False
        torch.backends.cuda.matmul.allow_tf32=False
        torch.manual_seed(int(seed))
        torch.cuda.manual_seed_all(int(seed))
        model=torch.nn.Sequential(torch.nn.Linear(A.shape[1],64),torch.nn.ReLU(),
                                  torch.nn.Linear(64,32),torch.nn.ReLU(),torch.nn.Linear(32,1))
        for layer in model:
            if isinstance(layer,torch.nn.Linear):
                torch.nn.init.xavier_uniform_(layer.weight)
                bound=(6/(layer.in_features+layer.out_features))**.5
                torch.nn.init.uniform_(layer.bias,-bound,bound)
        model=model.to(device)
        X=torch.as_tensor(np.ascontiguousarray(A,dtype=np.float32),device=device)
        target=torch.as_tensor(np.asarray(y,dtype=np.float32).reshape(-1,1),device=device)
        test=torch.as_tensor(np.ascontiguousarray(B,dtype=np.float32),device=device)
        generator=torch.Generator(device=device).manual_seed(int(seed))
        optimizer=torch.optim.Adam(model.parameters(),lr=MLP_CONFIG['learning_rate'],
                                    betas=tuple(MLP_CONFIG['betas']),eps=MLP_CONFIG['eps'],foreach=False,capturable=True)
        criterion=torch.nn.BCEWithLogitsLoss()
        weights=[layer.weight for layer in model if isinstance(layer,torch.nn.Linear)]
        model.train()
        def step(batch_x,batch_y):
            optimizer.zero_grad(set_to_none=True)
            loss=criterion(model(batch_x),batch_y)
            penalty=sum(w.square().sum() for w in weights)
            loss=loss+MLP_CONFIG['alpha']/(2*len(batch_x))*penalty
            loss.backward()
            optimizer.step()
        graphs={}
        warmups={}
        stream=torch.cuda.Stream(device=device)
        stream.wait_stream(torch.cuda.current_stream(device))
        with torch.cuda.stream(stream):
            for epoch in range(MLP_CONFIG['epochs']):
                order=torch.randperm(len(X),generator=generator,device=device)
                for start in range(0,len(X),MLP_CONFIG['batch_size']):
                    idx=order[start:start+MLP_CONFIG['batch_size']]
                    size=len(idx)
                    if not capture_graph:
                        step(X[idx],target[idx])
                        continue
                    if warmups.get(size,0)<3:
                        # These are real scheduled SGD steps, never extra updates.
                        step(X[idx],target[idx])
                        warmups[size]=warmups.get(size,0)+1
                    elif size not in graphs:
                        bx,by=X[idx].clone(),target[idx].clone()
                        graph=torch.cuda.CUDAGraph()
                        with torch.cuda.graph(graph,stream=stream):
                            step(bx,by)  # Capture records the update; replay executes it once.
                        graph.replay()
                        graphs[size]=(graph,bx,by)
                    else:
                        graph,bx,by=graphs[size]
                        bx.copy_(X[idx]);by.copy_(target[idx])
                        graph.replay()
        torch.cuda.current_stream(device).wait_stream(stream)
        model.eval()
        with torch.no_grad():
            prediction=torch.sigmoid(model(test)).reshape(-1).cpu().numpy().astype(np.float64)
        torch.cuda.synchronize(device)
        return prediction
