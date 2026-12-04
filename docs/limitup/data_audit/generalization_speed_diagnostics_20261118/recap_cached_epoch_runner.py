"""Diagnostic prototype only: reusable epoch CUDA graph, fully reset per fit."""
import os
from collections import OrderedDict
import numpy as np
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import torch
torch.use_deterministic_algorithms(True)
torch.backends.cuda.matmul.allow_tf32=False
torch.backends.cudnn.allow_tf32=False
torch.backends.cudnn.benchmark=False

def initial_model(d,seed):
 torch.manual_seed(int(seed));torch.cuda.manual_seed_all(int(seed))
 model=torch.nn.Sequential(torch.nn.Linear(d,64),torch.nn.ReLU(),torch.nn.Linear(64,32),torch.nn.ReLU(),torch.nn.Linear(32,1))
 for layer in model:
  if isinstance(layer,torch.nn.Linear):
   torch.nn.init.xavier_uniform_(layer.weight)
   bound=(6/(layer.in_features+layer.out_features))**.5
   torch.nn.init.uniform_(layer.bias,-bound,bound)
 return model

class Runner:
 def __init__(self,n,d,index=0):
  self.device=torch.device('cuda',index);self.n=n
  self.stream=torch.cuda.Stream(device=self.device)
  self.stream.wait_stream(torch.cuda.current_stream(self.device))
  with torch.cuda.stream(self.stream):
   self.model=initial_model(d,0).to(self.device)
   self.X=torch.zeros((n,d),device=self.device)
   self.y=torch.zeros((n,1),device=self.device)
   self.order=torch.arange(n,device=self.device)
   self.optimizer=torch.optim.Adam(self.model.parameters(),lr=.001,betas=(.9,.999),eps=1e-8,foreach=False,capturable=True)
   self.criterion=torch.nn.BCEWithLogitsLoss()
   self.weights=[l.weight for l in self.model if isinstance(l,torch.nn.Linear)]
   sizes={min(n,512),n%512 or min(n,512)}
   for size in sizes:
    for _ in range(3):self.step(self.X[:size],self.y[:size])
   self.graph=torch.cuda.CUDAGraph()
   with torch.cuda.graph(self.graph,stream=self.stream):
    for start in range(0,n,512):
     idx=self.order[start:start+512]
     self.step(self.X[idx],self.y[idx])
  torch.cuda.current_stream(self.device).wait_stream(self.stream)
  torch.cuda.synchronize(self.device)
 def step(self,x,y):
  self.optimizer.zero_grad(set_to_none=True)
  loss=self.criterion(self.model(x),y)
  loss=loss+.001/(2*len(x))*sum(w.square().sum() for w in self.weights)
  loss.backward();self.optimizer.step()
 def fit(self,A,y,B,seed):
  fresh=initial_model(A.shape[1],seed)
  self.stream.wait_stream(torch.cuda.current_stream(self.device))
  with torch.cuda.stream(self.stream):
   with torch.no_grad():
    for a,b in zip(self.model.parameters(),fresh.parameters()):a.copy_(b)
    for state in self.optimizer.state.values():
     state['step'].zero_();state['exp_avg'].zero_();state['exp_avg_sq'].zero_()
    self.X.copy_(torch.as_tensor(np.ascontiguousarray(A,dtype=np.float32)))
    self.y.copy_(torch.as_tensor(np.asarray(y,dtype=np.float32).reshape(-1,1)))
   self.model.train()
   generator=torch.Generator(device=self.device).manual_seed(int(seed))
   for _ in range(20):
    order=torch.randperm(self.n,generator=generator,device=self.device)
    self.order.copy_(order);self.graph.replay()
  torch.cuda.current_stream(self.device).wait_stream(self.stream)
  self.model.eval()
  with torch.no_grad():
   test=torch.as_tensor(np.ascontiguousarray(B,dtype=np.float32),device=self.device)
   p=torch.sigmoid(self.model(test)).reshape(-1).cpu().numpy().astype(np.float64)
  torch.cuda.synchronize(self.device)
  return p

cache=OrderedDict()
def fit(A,y,B,seed,index=0):
 key=(len(A),A.shape[1],index)
 if key not in cache:cache[key]=Runner(*key)
 runner=cache.pop(key);cache[key]=runner
 return runner.fit(A,y,B,seed)
