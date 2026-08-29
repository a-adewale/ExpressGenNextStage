import { z } from "zod";
const F={
  action: z.string(),
  payload: z.unknown().nullable(),
  createdAt: z.coerce.date(),
};
const createShape={
  action: F.action,
  payload: F.payload.optional(),
  createdAt: F.createdAt.optional(),
};
export const createSchema=z.object(createShape).strict();
export const putSchema=z.object(createShape).strict();
export const patchSchema=z.object(createShape).partial().strict().refine(v=>Object.keys(v).length>0,{message:"at least one field is required"});