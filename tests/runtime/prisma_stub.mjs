export function matches(row,where){
  if(!where) return true;
  for(const [k,v] of Object.entries(where)){
    if(k==="AND"){ if(!v.every(x=>matches(row,x))) return false; continue; }
    if(typeof v === "object" && v!==null){ if("equals" in v && row[k]!==v.equals) return false; }
    else if(row[k]!==v) return false;
  }
  return true;
}
