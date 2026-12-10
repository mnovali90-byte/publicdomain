"""Orologio finto per la prova a vuoto (DATA_FINTA, ISO in UTC). Solo per prove: mai nei giri veri."""
import os, datetime as _dt, time as _time
_f = os.environ.get("DATA_FINTA")
if _f:
    _finto = _dt.datetime.fromisoformat(_f).replace(tzinfo=_dt.timezone.utc)
    _scarto = _finto.timestamp() - _time.time()
    _vero_time = _time.time
    class _Date(_dt.date):
        @classmethod
        def today(cls):
            d = _dt.datetime.fromtimestamp(_vero_time() + _scarto)
            return cls(d.year, d.month, d.day)
    class _DateTime(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return _dt.datetime.fromtimestamp(_vero_time() + _scarto, tz).replace() if tz else cls.fromtimestamp(_vero_time() + _scarto)
        @classmethod
        def utcnow(cls):
            return cls.utcfromtimestamp(_vero_time() + _scarto)
        @classmethod
        def today(cls):
            return cls.fromtimestamp(_vero_time() + _scarto)
    _dt.date = _Date
    _dt.datetime = _DateTime
