function summary=run_reference_batch()
% Native-resolution run over all 20 bundled pairs; never select only successes.
root=fileparts(fileparts(mfilename('fullpath')));
summary=struct('pair_id',{},'status',{},'note',{});
for k=1:20
    id=num2str(k); run_name=['baseline_pair' id '_native'];
    record=fullfile(root,'results',run_name,'run.json');
    if isfile(record)
        r=jsondecode(fileread(record));
        if strcmp(r.status,'completed')
            summary(end+1)=struct('pair_id',id,'status','completed','note','Existing run retained'); %#ok<AGROW>
            continue;
        end
    end
    try
        run_baseline(id,0,run_name);
        summary(end+1)=struct('pair_id',id,'status','completed','note',''); %#ok<AGROW>
    catch err
        summary(end+1)=struct('pair_id',id,'status','failed','note',err.message); %#ok<AGROW>
        fprintf(2,'PAIR %s FAILED: %s\n',id,err.message);
    end
    fprintf('BATCH CHECKPOINT %d/20\n',k);
end
fid=fopen(fullfile(root,'results','batch_status.json'),'w','n','UTF-8');
fprintf(fid,'%s',jsonencode(summary,PrettyPrint=true)); fclose(fid);
end
