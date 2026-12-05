import pickle,sys,collections
sys.path.insert(0,'/tmp/audit/shim'); sys.path.insert(0,'src')
D='docs/evaluation/default_model/stored_answers/'
def ans(p): return pickle.load(open(D+f'answers_{p}.pickle','rb'))
