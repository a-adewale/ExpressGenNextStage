import jwt from "jsonwebtoken";
export function authenticate(req,res,next){
  const raw=req.get("authorization");
  if(!raw?.startsWith("Bearer ")) return res.status(401).json({error:"unauthorized"});
  try { req.user=jwt.verify(raw.slice(7),process.env.JWT_SECRET); return next(); }
  catch { return res.status(401).json({error:"unauthorized"}); }
}
export function requireRoles(roles){
  return (req,res,next)=> roles.length===0 || roles.includes(req.user?.role) ? next() : res.status(403).json({error:"forbidden"});
}