from collections import defaultdict
from datetime import date

from .contracts import QuotaLicense


class LicensePool:
    """各市场共用同一授权池，每单按用量占额度，合计不得超额。"""

    def __init__(self, raw_licenses, as_of: date):
        self.quota = {}
        self.used = defaultdict(float)
        self.bad_licenses = []
        for index, raw in enumerate(raw_licenses):
            try:
                lic = QuotaLicense.parse(raw)
            except ValueError as problem:
                self.bad_licenses.append({'row': index, 'status': 'BAD_LICENSE', 'detail': str(problem)})
                continue
            # 授权失效：重算时不再向未发单开放；已发布单的占用由台账单独保留
            if lic.until_date < as_of:
                self.bad_licenses.append({'key': lic.key, 'status': 'LICENSE_EXPIRED',
                                          'until_date': lic.until_date.isoformat()})
                continue
            self.quota[lic.key] = lic.quota_meters

    def available(self, key):
        return self.quota.get(key, 0.0) - self.used.get(key, 0.0)

    def can_book(self, keys, volume):
        return all(key in self.quota and self.available(key) + 1e-9 >= volume for key in keys)

    def book(self, keys, volume):
        for key in keys:
            self.used[key] += volume

    def restore(self, keys, volume):
        for key in keys:
            self.used[key] -= volume

    def snapshot(self):
        return {key: {'quota_meters': self.quota[key],
                      'used_meters': self.used.get(key, 0.0),
                      'remaining_meters': self.available(key)}
                for key in sorted(self.quota)}
