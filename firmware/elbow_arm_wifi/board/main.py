# main.py - PERMANENT LOADER. Never updated over WiFi (ota.py refuses).
# Runs the app (web.py). If the app fails to start, runs recovery.py so the
# board can still be updated over WiFi.
import sys
try:
    import web
    web.run()
except Exception as e:
    sys.print_exception(e)
    try:
        with open('crash.txt', 'w') as f:
            sys.print_exception(e, f)
    except Exception:
        pass
    import recovery
    recovery.run()
