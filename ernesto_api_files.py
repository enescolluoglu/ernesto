"""Authenticated local multipart analysis and review-session creation."""
import csv
from typing import Literal
from xml.etree.ElementTree import ParseError
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from ernesto_files import prepare, analyze, review_report
from ernesto_storage import publish_review
import ernesto_api_review as reviews

UPLOAD_LIMIT=2*1024*1024
Format=Literal["csv","xliff12","xliff20","tmx","json","po"]


def load_upload(file):
    if file is None:
        return None
    data=file.file.read(UPLOAD_LIMIT+1)
    if len(data)>UPLOAD_LIMIT:
        raise HTTPException(413,"File exceeds 2 MiB")
    return data


def persist(report):
    rid, session = publish_review(
        reviews.ROOT, review_report(report)
    )
    return dict(
        review_id=str(rid),
        revision=0,
        summary=session.summary()
    )


def make_router(get_pipeline, inference_lock, config):
    router=APIRouter(prefix="/v1/files",tags=["Localization Files"])

    @router.post("/analyze")
    def run(
        format: Format=Form(...),
        file: UploadFile=File(...),
        source_file: UploadFile|None=File(None),
        glossary: UploadFile|None=File(None),
        language: str|None=Form(None),
        create_review: bool=Form(False)
    ):
        try:
            data=load_upload(file)
            source=load_upload(source_file)
            terms=load_upload(glossary)
            if sum(len(x) for x in (data,source,terms) if x is not None)>3*1024*1024:
                raise HTTPException(413,"Combined file limit is 3 MiB")
            try:
                prepared=prepare(format,data,config["supported_languages"],
                                 language or None,source,terms,max_rows=100)
            except (ValueError,ParseError,UnicodeError,csv.Error,RecursionError,LookupError):
                raise HTTPException(422,"Invalid or unsupported file or language; check format and limits") from None
            with inference_lock:
                report=analyze(format,prepared,get_pipeline(),config["domain"])
            if create_review:
                report["review"]=persist(report)
            return report
        finally:
            for f in (file,source_file,glossary):
                if f is not None:
                    f.file.close()
    return router
