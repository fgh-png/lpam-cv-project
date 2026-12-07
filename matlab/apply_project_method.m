function [a,b,x,y,regions]=apply_project_method(data,method,policy)
% Frozen production paths. Candidate scoring/geometry are part of correction.
assert(ismember(method,policy.release.methods),'Unknown method');regions=struct([]);
if strcmp(method,'lpam')
    [a,b,x,y]=seamImproving(data.warp1,data.warp2,data.a0,data.b0);
elseif strcmp(method,'seam_only')
    % No observer/geometry penalty is needed for the seam-only comparator.
    [a,b,x,y,regions]=aggressive_expansion_lpam(data.warp1,data.warp2,data.a0,data.b0,'best64',policy.aggressive);
else
    label=method;if strcmp(method,'visibility'),label='visible';end
    index=find(strcmp({policy.ablation.groups.label},label));assert(isscalar(index));
    group=policy.ablation.groups(index);cfg=policy.base;fields=fieldnames(group);
    for k=1:numel(fields),cfg.(fields{k})=group.(fields{k});end
    [a,b,x,y,regions]=geometry_visibility_lpam(data.warp1,data.warp2,data.a0,data.b0,policy.release.lambda,cfg);
end
assert(all(isfinite(x),'all')&&all(isfinite(y),'all')&&~any(a&b,'all'),'Invalid method output');
end
