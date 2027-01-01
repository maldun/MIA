#!/usr/bin/env python
# -*- coding: utf-8 -*-
#MIA - MIA Is not an Assistant
#Copyright (C) 2017  Stefan Reiterer

#This program is free software: you can redistribute it and/or modify
#it under the terms of the GNU General Public License as published by
#the Free Software Foundation, either version 3 of the License, or
#(at your option) any later version.

#This program is distributed in the hope that it will be useful,
#but WITHOUT ANY WARRANTY; without even the implied warranty of
#MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#GNU General Public License for more details.

#You should have received a copy of the GNU General Public License
#along with this program.  If not, see <http://www.gnu.org/licenses/>.
import json
import os
import signal
import subprocess
import sys
import threading

# --version answers before the app is imported: the import already opens the stores and the model settings (T-LIVE-01)
if __name__ == "__main__" and sys.argv[1:] == ["--version"]:
    from .version import label
    print(label())
    sys.exit(0)
from .web_app import socketio, app, comm, WEB_PORT, scheduler, time_update_trigger, _votes_store, sync_copy, ship_code_tool
from .utils import get_own_ip
from .tls_proxy import start_https_proxy
from . import tailscale_serve
from .constants import HTTPS_PORT_KEY, TAILSCALE_KEY
from .shutdown import install_term_handler, stop_process, graceful_shutdown, close_database, DEFAULT_PAUSE

from .constants import CFG_FILE, LOG_FNAME
from .config import ensure as ensure_config, warning as config_warning
from . import first_account
from .constants import ACCOUNTS_DIR_KEY
fpath = os.path.split(__file__)[0]
cfg_file = os.path.join(fpath,CFG_FILE)
if os.path.basename(cfg_file) == "setup_cfg.json":
    cfg_file, _created = ensure_config(fpath)
    if _created:
        print("First start on this machine: setup_cfg.json was made from setup_cfg.example.json. Adjust it (paths, models, ports) and start MIA again if needed.")
    # REQ-OPR-003: after an update the example may have options this machine's file lacks; their defaults apply, so this only warns
    _missing_options = config_warning(fpath)
    if _missing_options:
        print(_missing_options)
TEMPLATE_DIR = "templates"
STATIC_DIR = os.path.join(TEMPLATE_DIR,"static")
static_folder = os.path.join(fpath,STATIC_DIR)

with open(cfg_file,'r') as jp:
    cfg = json.load(jp)


def start_backend():
    """the backend's start steps before the first answer: AutoSync of the copy while it is on (REQ-API-062), then the code tool's entry (REQ-CODE-022); the checks call it too (TR-TRANSFER-009)"""
    sync_copy("start")
    ship_code_tool()


def stop_list(https_proc=None, speak_proc=None, tailscale_started=False):
    """the orderly stop, one step after the other: the copy is synced after the last answer and before the database is closed (REQ-API-062)"""
    return [("save history", comm.dump_history),
            ("sync the copy", lambda: sync_copy("stop")),
            ("close the database", lambda: close_database(_votes_store)),
            ("stop tailscale serve", lambda: tailscale_serve.stop_serve(WEB_PORT) if tailscale_started else None),
            ("stop https proxy", lambda: stop_process(https_proc,"https proxy",group=True)),
            ("stop speech process", lambda: stop_process(speak_proc,"speech process",group=True))]


if __name__ == "__main__":
    https_proc = None
    speak_proc = None
    tailscale_started = False
    # REQ-OPR-002 (D-136): the first start offers the owner account once (the page cannot make the first one); the marker lives in the data folder
    first_account.offer(os.path.join(fpath, "data"),
                        os.path.join(fpath, cfg.get(ACCOUNTS_DIR_KEY, "data/db")))
    # Ctrl+C, SIGTERM and the commands /break! and /goodnight! all end in the same orderly shutdown below
    install_term_handler()
    try:
        # the same interpreter as MIA itself (the commands used to name one fixed Python version)
        cmd_speak = [sys.executable,os.path.join(fpath,"speak.py"),cfg_file]
        cmd_llama = [sys.executable,os.path.join(fpath,"install_lama.py"),cfg_file]
        
        lock = threading.Lock()
        with lock:
            llama_proc = subprocess.Popen(cmd_llama)
            print(f"llama process started with {llama_proc.pid}")
            # own session: Ctrl+C in the terminal reaches only MIA, which stops the helper in order
            speak_proc = subprocess.Popen(cmd_speak,start_new_session=True)
            print(f"speak process started with {speak_proc.pid}")
            llama_proc.wait()
            print("llama proc finished!")
            
            comm.calibrate()
            # a little trickery ... make the main process pid known ...
            # left here for future reference ...
            #app.config[MAIN_THREAD_ID_KEY] = os.getpid()
            host_ip = get_own_ip()
            #host_ip=None
            # listen on all addresses (localhost and LAN), "host" in the cfg file can restrict this.
            # The character needs a secure context: http://localhost:<web_port> or the https proxy.
            host = cfg.get("host","0.0.0.0")
            https_proc = start_https_proxy(cfg,fpath,WEB_PORT)
            print(f"MIA: http://localhost:{WEB_PORT}")
            token, token_source = app.config.get("EDITOR_TOKEN_INFO", (None, ""))
            if token:
                print(f"Expression editor token (asked once per device before presets can be changed): {token}   [{token_source}]")
            else:
                print("Expression editor: no token, everyone who can reach the page may change presets")
            if https_proc is not None:
                print(f"MIA (https, for other devices): https://{host_ip}:{cfg[HTTPS_PORT_KEY]}")
            if cfg.get(TAILSCALE_KEY):
                served = tailscale_serve.start_serve(WEB_PORT)
                tailscale_started = served["ok"]
                print(f"MIA (Tailscale, only your tailnet): {served['url']}" if served["ok"] else f"Tailscale: {served['message']}")
            start_backend()
            # allow_unsafe_werkzeug: without a terminal (service, container) Flask-SocketIO refuses the Werkzeug server; MIA is a personal app behind its own port
            socketio.run(app, host=host,debug=False,port=WEB_PORT,allow_unsafe_werkzeug=True)
            
    except KeyboardInterrupt:
        print("MIA is shutting down ...")
    finally:
        # one step after the other with a short pause, instead of everything at the same instant
        graceful_shutdown(stop_list(https_proc, speak_proc, tailscale_started), pause=cfg.get("shutdown_pause",DEFAULT_PAUSE))
        print("MIA stopped.")
