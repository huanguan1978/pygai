#!/usr/bin/env python
# -*- coding:utf-8 -*-

import logging, json, io
from typing import cast
from http import HTTPStatus

import inject
from jsend import error, success

from bottle import Bottle, request, response, FileUpload
from gai.jsonvalidate import JsonValidateResult, jsonValidate, jsendSchemaInteraction

from google import genai
from google.genai import errors as genai_errors
from google.genai._gaos.types import BaseModel

aiInteraction = Bottle()


@aiInteraction.route('/index/') # type: ignore
def index():
    return 'intraction'

@aiInteraction.route('/create/', method=['POST','OPTIONS'], auth='username') # type: ignore
def create(injector:inject.Injector):

    response.headers['Content-Type'] = 'application/json'
    formData:dict = request.forms # type: ignore
    param = json.loads(formData['param'])

    jsonResult:JsonValidateResult = jsonValidate(
        param, jsendSchemaInteraction
    )
    if not jsonResult.ok:
        response.status = HTTPStatus.BAD_REQUEST
        return error(jsonResult.message).stringify(ensure_ascii=False)

    logger = logging.getLogger(__name__)

    try:
        client = injector.get_instance(genai.Client)
        interaction = cast(
            BaseModel,
            client.interactions.create(**param),
        )
    except genai_errors.APIError as exc:
        response.status = exc.code
        return error(str(exc)).stringify(ensure_ascii=False)
    except ValueError as exc:
        logger.exception('Gemini SDK rejected the request or response')
        response.status = HTTPStatus.BAD_GATEWAY
        return error(str(exc)).stringify(ensure_ascii=False)
    except Exception:
        logger.exception('Unexpected error while creating Gemini interaction')
        response.status = HTTPStatus.INTERNAL_SERVER_ERROR
        return error('Internal server error');

    return success(interaction.to_dict()).stringify(ensure_ascii=False)


@aiInteraction.route('/upload/', method=['POST','OPTIONS'], auth='username') # type: ignore
def upload(injector:inject.Injector):

    response.headers['Content-Type'] = 'application/json'
    logger = logging.getLogger(__name__)
    client = injector.get_instance(genai.Client)

    upload:None|FileUpload = request.files.getone('filename') # type: ignore
    if not upload:
        message = 'upload required';
        logger.error(message)   
        response.status = HTTPStatus.BAD_REQUEST
        return error('upload required')

    content_type:str = upload.content_type # type: ignore
    raw_filename:str = upload.raw_filename
    filename:str = upload.filename # type: ignore
    logger.debug(f'filename: {filename}; raw_filename: {raw_filename}; content_type: {content_type}')

    myfile: genai.types.File | None = None
    upload_error: Exception | None = None

    # mime, _  = guess_type(filename)
    config = genai.types.UploadFileConfig(mime_type=content_type, display_name=raw_filename)
    logger.debug(f'UploadFileConfig, {config}')
    memory_file = io.BytesIO()
    try:
        upload._copy_file(memory_file) # type: ignore
        memory_file.seek(0)
        myfile = client.files.upload(file=memory_file, config=config)
    except Exception as e:
        upload_error = e
    finally:
        memory_file.close()
        if upload:
            upload.file.close()

    if upload_error is not None:
        logger.error(upload_error)
        response.status = HTTPStatus.BAD_GATEWAY
        return error(str(upload_error))

    if myfile is None:
        message = 'Upload completed without returning a file';
        logger.error(message)
        response.status = HTTPStatus.INTERNAL_SERVER_ERROR
        return error(message)

    return success(myfile.model_dump(mode="json", by_alias=True, exclude_none=True)).stringify(ensure_ascii=False)
