import { Router } from "express";
import prisma from "../lib/prisma.js";
import { authenticate, requireRoles } from "../middleware/auth.js";
import { validate } from "../lib/validation.js";
import { parsePagination, parseFilters } from "../lib/query.js";
import { createSchema, putSchema, patchSchema } from "../validation/Comment.js";
const router=Router();
const READ_ROLES=["admin", "member"];
const WRITE_ROLES=["admin", "member"];
const FILTER_FIELDS=["body", "createdAt", "authorId", "taskId"];
const PK="id";
function parsePk(raw){ const n=Number(raw); return Number.isSafeInteger(n)?n:null; }
const readStack=[authenticate,requireRoles(READ_ROLES)];
const writeStack=[authenticate,requireRoles(WRITE_ROLES)];

// NEXT-STAGE GAP: read policy is NOT composed with client filters yet.
router.get("/", ...readStack, async (req,res,next)=>{
  try {
    const clientWhere=parseFilters(req.query,FILTER_FIELDS);
    const page=parsePagination(req.query);
    const rows=await prisma.comment.findMany({where:clientWhere,...page,orderBy:{[PK]:"asc"}});
    return res.json(rows);
  } catch(e){ return next(e); }
});

router.get("/:id", ...readStack, async (req,res,next)=>{
  const id=parsePk(req.params.id); if(id===null) return res.status(404).json({error:"not_found"});
  try {
    const row=await prisma.comment.findUnique({where:{[PK]:id}});
    return row?res.json(row):res.status(404).json({error:"not_found"});
  } catch(e){ return next(e); }
});

router.post("/", ...writeStack, async (req,res,next)=>{
  const data=validate(createSchema,req.body,res); if(data===null) return;
  data["authorId"]=req.user.id;
  try { const row=await prisma.comment.create({data}); return res.status(201).json(row); }
  catch(e){ return next(e); }
});

router.put("/:id", ...writeStack, async (req,res,next)=>{
  const id=parsePk(req.params.id); if(id===null) return res.status(404).json({error:"not_found"});
  const data=validate(putSchema,req.body,res); if(data===null) return;
  try {
    const result=await prisma.comment.updateMany({where:{[PK]:id,"authorId":req.user.id},data});
    if(result.count===0) return res.status(404).json({error:"not_found"});
    return res.json(await prisma.comment.findUnique({where:{[PK]:id}}));
  } catch(e){ return next(e); }
});

router.patch("/:id", ...writeStack, async (req,res,next)=>{
  const id=parsePk(req.params.id); if(id===null) return res.status(404).json({error:"not_found"});
  const data=validate(patchSchema,req.body,res); if(data===null) return;
  try {
    const result=await prisma.comment.updateMany({where:{[PK]:id,"authorId":req.user.id},data});
    if(result.count===0) return res.status(404).json({error:"not_found"});
    return res.json(await prisma.comment.findUnique({where:{[PK]:id}}));
  } catch(e){ return next(e); }
});

router.delete("/:id", ...writeStack, async (req,res,next)=>{
  const id=parsePk(req.params.id); if(id===null) return res.status(404).json({error:"not_found"});
  try {
    const result=await prisma.comment.deleteMany({where:{[PK]:id,"authorId":req.user.id}}); if(result.count===0) return res.status(404).json({error:"not_found"}); return res.status(204).send();
  } catch(e){ return next(e); }
});
export default router;