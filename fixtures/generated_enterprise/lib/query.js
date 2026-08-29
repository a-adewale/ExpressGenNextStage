// First-pass generated query parser. SECURITY NOTE: owner policy is not composed here yet.
export function parsePagination(query){
  const limit=Math.min(Math.max(Number.parseInt(query.limit ?? "50",10)||50,1),200);
  const offset=Math.max(Number.parseInt(query.offset ?? "0",10)||0,0);
  return {take:limit,skip:offset};
}
export function parseFilters(query,allowed){
  const where={};
  for(const [key,value] of Object.entries(query)){
    const match=/^filter\[([A-Za-z_][A-Za-z0-9_]*)(?::(eq|ne|lt|lte|gt|gte|in))?\]$/.exec(key);
    if(!match) continue;
    const [,field,op="eq"]=match;
    if(!allowed.includes(field)) throw new Error(`filter field ${field} not allowed`);
    if(op==="eq") where[field]=value;
    else if(op==="in") where[field]={in:String(value).split(",")};
    else { const map={ne:'not',lt:'lt',lte:'lte',gt:'gt',gte:'gte'}; where[field]={[map[op]]:value}; }
  }
  return where;
}