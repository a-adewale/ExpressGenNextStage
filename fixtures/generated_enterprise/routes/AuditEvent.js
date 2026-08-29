import { Router } from "express";
import prisma from "../lib/prisma.js";
import { authenticate, requireRoles } from "../middleware/auth.js";
import { validate } from "../lib/validation.js";
import { parsePagination, parseFilters } from "../lib/query.js";
import { createSchema, putSchema, patchSchema } from "../validation/AuditEvent.js";
const router=Router();
const READ_ROLES=["admin"];
const WRITE_ROLES=["admin"];
const FILTER_FIELDS=["action", "payload", "createdAt"];
const PK="id";
function parsePk(raw){ return raw||null; }
const readStack=[authenticate,requireRoles(READ_ROLES)];
const writeStack=[authenticate,requireRoles(WRITE_ROLES)];

// NEXT-STAGE GAP: read policy is NOT composed with client filters yet.
router.get("/", ...readStack, async (req,res,next)=>{
  try {
    const clientWhere=parseFilters(req.query,FILTER_FIELDS);
    const page=parsePagination(req.query);
    const rows=await prisma.auditEvent.findMany({where:clientWhere,...page,orderBy:{[PK]:"asc"}});
    return res.json(rows);
  } catch(e){ return next(e); }
});

router.get("/:id", ...readStack, async (req,res,next)=>{
  const id=parsePk(req.params.id); if(id===null) return res.status(404).json({error:"not_found"});
  try {
    const row=await prisma.auditEvent.findUnique({where:{[PK]:id}});
    return row?res.json(row):res.status(404).json({error:"not_found"});
  } catch(e){ return next(e); }
});

router.post("/", ...writeStack, async (req,res,next)=>{
  const data=validate(createSchema,req.body,res); if(data===null) return;
  try { const row=await prisma.auditEvent.create({data}); return res.status(201).json(row); }
  catch(e){ return next(e); }
});

router.put("/:id", ...writeStack, async (req,res,next)=>{
  const id=parsePk(req.params.id); if(id===null) return res.status(404).json({error:"not_found"});
  const data=validate(putSchema,req.body,res); if(data===null) return;
  try {
    const row=await prisma.auditEvent.update({where:{[PK]:id},data}); return res.json(row);
  } catch(e){ return next(e); }
});

router.patch("/:id", ...writeStack, async (req,res,next)=>{
  const id=parsePk(req.params.id); if(id===null) return res.status(404).json({error:"not_found"});
  const data=validate(patchSchema,req.body,res); if(data===null) return;
  try {
    const row=await prisma.auditEvent.update({where:{[PK]:id},data}); return res.json(row);
  } catch(e){ return next(e); }
});

router.delete("/:id", ...writeStack, async (req,res,next)=>{
  const id=parsePk(req.params.id); if(id===null) return res.status(404).json({error:"not_found"});
  try {
    await prisma.auditEvent.delete({where:{[PK]:id}}); return res.status(204).send();
  } catch(e){ return next(e); }
});
export default router;