from pattern_rights.motif_brief import run as motif_brief
from pattern_rights.pattern_versions import run as pattern_versions
from pattern_rights.palette_index import run as palette_index
from pattern_rights.territory_rights import run as territory_rights
from pattern_rights.swatch_distance import run as swatch_distance
from pattern_rights.license_shortlist import run as license_shortlist

STAGES = (motif_brief, pattern_versions, palette_index, territory_rights, swatch_distance, license_shortlist)
MODULES = ('motif_brief', 'pattern_versions', 'palette_index', 'territory_rights', 'swatch_distance', 'license_shortlist')


def through(sample, module):
    payload = {}
    for name, function in zip(MODULES, STAGES, strict=True):
        payload[name] = function(sample, payload)
        if name == module:
            return payload[name]
    raise KeyError(module)
