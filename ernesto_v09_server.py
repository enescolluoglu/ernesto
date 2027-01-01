"""Secure ERNESTO v0.9 launcher. Local single-process use only."""
import argparse
import os
import secrets
from pathlib import Path

def build(key, **kwargs):
    from ernesto_api import app,get_pipeline,_inference_lock,config
    from ernesto_api_files import make_router
    from ernesto_secure import gateway
    if not getattr(app.state,"v09_installed",False):
        app.include_router(make_router(lambda:get_pipeline(),_inference_lock,config))
        app.state.v09_installed=True
    app.version="0.9.7-dev"
    app.openapi_schema=None
    secured=gateway(app,key,**kwargs)
    app.openapi_schema["info"]["version"]=app.version
    return secured


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["serve","check"])
    args=parser.parse_args()
    os.chdir(Path(__file__).resolve().parent)
    os.environ["HF_HUB_OFFLINE"]="1"
    if args.action=="check":
        from check_files_v097 import run
        run()
    else:
        key=os.environ.get("ERNESTO_API_KEY")
        if not key:
            parser.error("Set ERNESTO_API_KEY first")
        import uvicorn
        uvicorn.run(build(key),host="127.0.0.1",port=8000,workers=1,
                    proxy_headers=False,access_log=False)


if __name__=="__main__":
    main()
