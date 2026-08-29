export function validate(schema,body,res){
  const parsed=schema.safeParse(body);
  if(parsed.success) return parsed.data;
  const messages=[];
  for(const issue of parsed.error.issues){
    if(issue.code === "unrecognized_keys") for(const key of issue.keys) messages.push(`Unknown or read-only field: ${key}`);
    else messages.push(issue.message);
  }
  res.status(400).json({error:"validation_failed",issues:messages});
  return null;
}