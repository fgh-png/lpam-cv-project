function digest=pixel_sha256(value)
% MATLAB column-major uint8 pixels; independent of PNG encoding/metadata.
md=java.security.MessageDigest.getInstance('SHA-256');md.update(uint8(value(:)));
bytes=typecast(md.digest(),'uint8');digest=lower(reshape(dec2hex(bytes,2)',1,[]));
end
