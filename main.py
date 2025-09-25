#!/usr/bin/env python3

"""Main script."""

import io
from enum import Enum

import pandoc
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse, StreamingResponse
from pydantic import BaseModel


class InputFormat(str, Enum):
    markdown = "markdown"
    commonmark = "commonmark"
    gfm = "gfm"
    markdown_strict = "markdown_strict"
    markdown_mmd = "markdown_mmd"
    markdown_phpextra = "markdown_phpextra"
    dokuwiki = "dokuwiki"
    mediawiki = "mediawiki"
    textile = "textile"
    rst = "rst"
    org = "org"
    creole = "creole"
    bibtex = "bibtex"
    biblatex = "biblatex"
    csljson = "csljson"
    ris = "ris"
    jira = "jira"
    twiki = "twiki"
    tikiwiki = "tikiwiki"
    vimwiki = "vimwiki"
    html = "html"
    latex = "latex"
    pod = "pod"
    t2t = "t2t"
    typst = "typst"
    djot = "djot"


class OutputFormat(str, Enum):
    markdown = "markdown"
    commonmark = "commonmark"
    gfm = "gfm"
    markdown_strict = "markdown_strict"
    markdown_mmd = "markdown_mmd"
    markdown_phpextra = "markdown_phpextra"
    dokuwiki = "dokuwiki"
    mediawiki = "mediawiki"
    textile = "textile"
    rst = "rst"
    org = "org"
    creole = "creole"
    bibtex = "bibtex"
    biblatex = "biblatex"
    csljson = "csljson"
    ris = "ris"
    jira = "jira"
    twiki = "twiki"
    tikiwiki = "tikiwiki"
    vimwiki = "vimwiki"
    html = "html"
    latex = "latex"
    pod = "pod"
    t2t = "t2t"
    typst = "typst"
    djot = "djot"
    beamer = "beamer"
    revealjs = "revealjs"
    slidy = "slidy"
    dzslides = "dzslides"
    s5 = "s5"
    pdf = "pdf"
    rtf = "rtf"
    docx = "docx"
    epub = "epub"
    plain = "plain"
    asciidoc = "asciidoc"


class ConvertRequest(BaseModel):
    text: str
    input_options: list[str] | None = None
    output_options: list[str] | None = None
    input_format: InputFormat = InputFormat.markdown
    output_format: OutputFormat = OutputFormat.pdf


app = FastAPI()


def get_media_type(output_format: OutputFormat) -> str:
    media_types = {
        OutputFormat.pdf: "application/pdf",
        OutputFormat.html: "text/html",
        OutputFormat.docx: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",  # noqa: E501
        OutputFormat.epub: "application/epub+zip",
        OutputFormat.rtf: "application/rtf",
        OutputFormat.latex: "text/x-latex",
        OutputFormat.plain: "text/plain",
        OutputFormat.markdown: "text/markdown",
        OutputFormat.gfm: "text/markdown",
        OutputFormat.commonmark: "text/markdown",
        OutputFormat.rst: "text/x-rst",
        OutputFormat.textile: "text/x-textile",
        OutputFormat.asciidoc: "text/x-asciidoc",
        OutputFormat.org: "text/x-org",
    }
    return media_types.get(output_format, "text/plain")


@app.post(
    "/convert",
    responses={
        200: {
            "description": "The file in the requested format",
            "content": {"application/octet-stream": {}},
        }
    },
)
async def convert(request: ConvertRequest):
    doc = pandoc.read(
        request.text, format=request.input_format.value, options=request.input_options
    )

    content = pandoc.write(
        doc, format=request.output_format.value, options=request.output_options
    )
    media_type = get_media_type(request.output_format)

    if isinstance(content, bytes):
        return StreamingResponse(io.BytesIO(content), media_type=media_type)
    else:
        return PlainTextResponse(content, media_type=media_type)
