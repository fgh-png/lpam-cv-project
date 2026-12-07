function digest=sha256_file(path)
fid=fopen(path,'rb');assert(fid>=0,'Cannot read file');cleanup=onCleanup(@()fclose(fid));bytes=fread(fid,Inf,'*uint8');
md=java.security.MessageDigest.getInstance('SHA-256');md.update(bytes);value=typecast(md.digest(),'uint8');digest=lower(reshape(dec2hex(value,2)',1,[]));
end
