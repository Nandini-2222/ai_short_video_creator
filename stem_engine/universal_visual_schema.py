"""Topic-independent, bounded visual instruction schema. No executable code."""
import math

def validate_visual_plan(plan):
    def require(ok, message):
        if not ok: raise ValueError(message)
    def number(v, lo, hi):
        return type(v) in (int,float) and math.isfinite(v) and lo <= v <= hi
    def point(v):
        return isinstance(v,list) and len(v)==2 and all(number(x,-1,1) for x in v)
    require(isinstance(plan,dict) and set(plan)=={"objects","actions","duration"}, "Invalid plan fields")
    duration=plan["duration"]
    require(number(duration,3,60), "Invalid duration")
    objects,actions=plan["objects"],plan["actions"]
    require(isinstance(objects,list) and 1<=len(objects)<=12, "Invalid objects")
    require(isinstance(actions,list) and 1<=len(actions)<=24, "Invalid actions")
    ids=set()
    for obj in objects:
        require(isinstance(obj,dict) and set(obj)=={"id","shape","label","position"}, "Invalid object fields")
        ident=obj["id"]
        require(isinstance(ident,str) and ident.isidentifier() and len(ident)<=24 and ident not in ids,"Invalid object id")
        require(obj["shape"] in ("circle","rectangle","dot","triangle"),"Unsupported shape")
        require(isinstance(obj["label"],str) and len(obj["label"])<=40,"Invalid label")
        require(point(obj["position"]),"Invalid position")
        ids.add(ident)
    end=0
    for action in actions:
        require(isinstance(action,dict),"Invalid action")
        op=action.get("op")
        fields={"move":{"to"},"rotate":{"degrees"},"highlight":set(),"connect":{"target"},"reveal":set(),"hide":set(),"state":{"label"}}
        require(isinstance(op,str) and op in fields,"Unsupported operation")
        require(set(action)=={"op","id","start","seconds"}|fields[op],"Invalid action fields")
        require(isinstance(action["id"],str) and action["id"] in ids,"Unknown object")
        start,seconds=action["start"],action["seconds"]
        require(number(start,0,duration) and number(seconds,0.2,duration) and start>=end-1e-8 and start+seconds<=duration+1e-8,"Invalid or overlapping timing")
        end=start+seconds
        if op=="move": require(point(action["to"]),"Invalid destination")
        if op=="rotate": require(number(action["degrees"],-720,720),"Invalid rotation")
        if op=="connect": require(isinstance(action["target"],str) and action["target"] in ids and action["target"]!=action["id"],"Invalid connection")
        if op=="state": require(isinstance(action["label"],str) and len(action["label"])<=40,"Invalid state label")
    return True
