function [risk,J,smax,smin]=geometry_map_diagnostics(mx,my,cfg)
[xx,xy]=gradient(mx);[yx,yy]=gradient(my);J=xx.*yy-xy.*yx;
f2=xx.^2+xy.^2+yx.^2+yy.^2;disc=sqrt(max(0,f2.^2-4*J.^2));
smax=sqrt(max(0,(f2+disc)/2));smin=sqrt(max(0,(f2-disc)/2));
hinge=max(0,log2(max(smax,cfg.singular_floor)/cfg.scale_limit))+max(0,log2(1./(cfg.scale_limit*max(smin,cfg.singular_floor))));
risk=min(cfg.scale_cost_cap,hinge)+cfg.topology_cost*((J < -cfg.determinant_epsilon)|(abs(J)<=cfg.determinant_epsilon));
end
