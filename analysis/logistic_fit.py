"""Existing logistic fitter with additional parameter exports; no change in estimator."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import norm
from collections import defaultdict

def fit(rows):
    # Publication year in centuries; ordinary logistic likelihood, with a
    # recorded-adapter-profile cluster sandwich sensitivity for repeated items.
    x=np.column_stack([np.ones(len(rows)),[(r['year']-1600)/100 for r in rows]])
    y=np.array([r['value']=='yes' for r in rows],dtype=float)
    if not 0<y.sum()<len(y):
        return dict(n=len(rows),yes=int(y.sum()),adapter_profile_clusters=len({r['cluster'] for r in rows}),
            model_status='not estimable: outcome constant',odds_ratio_per_century=None,
            cluster_95_ci_low=None,cluster_95_ci_high=None,cluster_wald_p=None,ordinary_wald_p=None)
    def fun(b):return float(np.sum(np.logaddexp(0,x@b)-y*(x@b)))
    def jac(b):return x.T@(expit(x@b)-y)
    res=minimize(fun,np.array([np.log((y.sum()+.5)/(len(y)-y.sum()+.5)),0.]),jac=jac,method='BFGS',options={'gtol':1e-8})
    if np.max(np.abs(jac(res.x)))>1e-5:raise ValueError('Logistic trend did not converge')
    p=expit(x@res.x);bread=np.linalg.inv(x.T@((p*(1-p))[:,None]*x))
    grouped=defaultdict(lambda:np.zeros(2))
    for r,score in zip(rows,x*(y-p)[:,None]):grouped[r['cluster']]+=score
    g,n=len(grouped),len(rows)
    meat=sum(np.outer(s,s) for s in grouped.values())
    cov=bread@meat@bread*(g/(g-1))*((n-1)/(n-2))
    se=float(np.sqrt(cov[1,1]));beta=float(res.x[1]);z=beta/se
    return dict(n=n,yes=int(y.sum()),adapter_profile_clusters=g,model_status='estimated',
        intercept=float(res.x[0]), slope_per_century=beta,
        intercept_cluster_se=float(np.sqrt(cov[0,0])), slope_cluster_se=se,
        intercept_ci_low=float(res.x[0]-1.96*np.sqrt(cov[0,0])),
        intercept_ci_high=float(res.x[0]+1.96*np.sqrt(cov[0,0])),
        slope_ci_low=beta-1.96*se, slope_ci_high=beta+1.96*se,
        odds_ratio_per_century=float(np.exp(beta)),cluster_95_ci_low=float(np.exp(beta-1.96*se)),
        cluster_95_ci_high=float(np.exp(beta+1.96*se)),cluster_wald_p=float(2*norm.sf(abs(z))),
        ordinary_wald_p=float(2*norm.sf(abs(beta/np.sqrt(bread[1,1])))))

