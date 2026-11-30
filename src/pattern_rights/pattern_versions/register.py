from collections import defaultdict
from datetime import datetime
from json import dumps

from .contracts import MotifRevision


def selected_at(archive, instant):
    editions=defaultdict(list)
    issues=[]
    for index, raw in enumerate(archive):
        try:
            item=MotifRevision.parse(raw)
        except ValueError as error:
            issues.append({"row":index,"status":"BAD_ASSET_REVISION","detail":str(error)})
            continue
        if item.listed <= instant and item.approved <= instant:
            editions[item.id].append(raw)
    documents=[]
    for ident, revisions in sorted(editions.items()):
        highest=max(row["revision"] for row in revisions)
        current=[row for row in revisions if row["revision"]==highest]
        if len({dumps(row,sort_keys=True) for row in current})>1:
            issues.append({"id":ident,"status":"REVISION_CONFLICT"})
        elif current[0]["retired"]:
            issues.append({"id":ident,"status":"ASSET_RETIRED"})
        else:
            documents.append(current[0])
    return documents, issues


def evaluate(case,brief):
    items,issues=selected_at(case["patterns"],datetime.fromisoformat(brief["as_of"]))
    return {"current":items,"rejects":issues,"input_revisions":len(case["patterns"]),"visible":len(items)}
