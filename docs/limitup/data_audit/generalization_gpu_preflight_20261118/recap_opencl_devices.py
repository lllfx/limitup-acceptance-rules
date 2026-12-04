import ctypes as C,json,subprocess
c=C.CDLL('/usr/local/cuda/lib64/libOpenCL.so')
n=C.c_uint();assert c.clGetPlatformIDs(0,None,C.byref(n))==0
p=(C.c_void_p*n.value)();assert c.clGetPlatformIDs(n,p,None)==0
c.clGetDeviceIDs.argtypes=[C.c_void_p,C.c_ulong,C.c_uint,C.c_void_p,C.c_void_p]
c.clGetDeviceInfo.argtypes=[C.c_void_p,C.c_uint,C.c_size_t,C.c_void_p,C.c_void_p]
rows=[]
for platform in range(n.value):
    k=C.c_uint();assert c.clGetDeviceIDs(p[platform],4,0,None,C.byref(k))==0
    devices=(C.c_void_p*k.value)();assert c.clGetDeviceIDs(p[platform],4,k,devices,None)==0
    for i,d in enumerate(devices):
        bus=C.c_uint();slot=C.c_uint();name=C.create_string_buffer(256)
        assert c.clGetDeviceInfo(d,0x4008,4,C.byref(bus),None)==0
        assert c.clGetDeviceInfo(d,0x4009,4,C.byref(slot),None)==0
        assert c.clGetDeviceInfo(d,0x102B,256,name,None)==0
        rows.append(dict(platform=platform,device=i,pci_bus=bus.value,pci_slot=slot.value,name=name.value.decode()))
nvml=subprocess.check_output(['nvidia-smi','--query-gpu=index,pci.bus_id','--format=csv,noheader'],text=True)
result=dict(opencl=rows,nvidia_smi=nvml)
print(json.dumps(result,indent=2))
