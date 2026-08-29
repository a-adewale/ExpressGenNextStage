import { z } from "zod";
const F={
  body: z.string(),
  createdAt: z.coerce.date(),
  taskId: z.number().int().refine(Number.isSafeInteger),
};
const createShape={
  body: F.body,
  createdAt: F.createdAt.optional(),
  taskId: F.taskId,
};
export const createSchema=z.object(createShape).strict();
export const putSchema=z.object(createShape).strict();
export const patchSchema=z.object(createShape).partial().strict().refine(v=>Object.keys(v).length>0,{message:"at least one field is required"});