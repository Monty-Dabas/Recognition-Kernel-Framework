"""Optional conventional quality controls for the frozen chronological EEG split.
Not part of the exact certificate; no hyperparameter search or test fitting.
Run with numpy==2.3.5 and scikit-learn==1.8.0.
"""
import argparse,csv,json,platform
from pathlib import Path
from fractions import Fraction as Q
import numpy as np
import sklearn
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from .threefold_replay import sourced,HERE
from .representation_replay import ck

def main():
    p=argparse.ArgumentParser();p.add_argument("--cache",type=Path,default=Path(".biological-data"));p.add_argument("--write",action="store_true");a=p.parse_args()
    with sourced(a.cache,"eeg.csv").open(newline="") as f:
        r=csv.reader(f);next(r);rows=[(tuple(round(Q(v)*100) for v in row[:-1]),int(row[-1])) for row in r]
    x=np.asarray([z for z,_ in rows],dtype=np.float64);y=np.asarray([z for _,z in rows])
    ck(len(x)==14980);cut=8988
    # Identical test indices for all models; delta and joint use previous known observation.
    banks={"level":(x,y,cut),"change":(x[1:]-x[:-1],y[1:],cut-1),"joint":(np.concatenate((x[1:],x[1:]-x[:-1]),axis=1),y[1:],cut-1)}
    result={"python":platform.python_version(),"numpy":np.__version__,"sklearn":sklearn.__version__,
            "train_indices":"level: 0..8987; change/joint: 1..8987","test_indices":"8988..14979",
            "models":{}}
    for name,(X,labels,n) in banks.items():
        result["models"][name]={}
        for k,m in {"standardized_logistic":make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=0)),
                    "hist_gradient_boosting":HistGradientBoostingClassifier(max_iter=100,max_leaf_nodes=31,random_state=0)}.items():
            m.fit(X[:n],labels[:n]);pred=m.predict(X[n:]);truth=labels[n:]
            result["models"][name][k]={"correct":int(np.sum(pred==truth)),"test":len(truth)}
    print(json.dumps(result,sort_keys=True,indent=2))
    if a.write:(HERE/"threefold_quality.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
if __name__=="__main__":main()
