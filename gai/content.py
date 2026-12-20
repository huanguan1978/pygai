#!/usr/bin/env python
# -*- coding:utf-8 -*-

import os.path, urllib.request, json
from datetime import datetime
import sqlite3, logging
import inject
import py_dbtable_helper as table
from ext import extMethod
from jsend import success, error

from bottle import Bottle, request, response
from injector import injector
from gai.jsonvalidate import JsonValidateResult, jsonValidate, jsendSchemaQuacking
from gai.publish import publish
import setting

aiContent = Bottle()


@aiContent.route('/index/') # type: ignore
def index():
    return 'Contenet'

@aiContent.route('/input/', method=['POST','OPTIONS'], auth='username') # type: ignore
def input(injector:inject.Injector):
   
    params:dict = request.params # type: ignore
    writetofile = True if params.get('writetofile', '') else False

    response.headers['Content-Type'] = 'application/json'
    data = {'id':0, 'text':'',}
    jsonBody:dict = request.json # type: ignore

    jsonResult:JsonValidateResult = jsonValidate(jsonBody, jsendSchemaQuacking)
    if not jsonResult.ok:
        response.status = 409
        return error(jsonResult.message)

    # jsonBody = jsend.loads(jsonBody)
    # print(jsonBody)
    inputData = jsonBody['data']

    extPromptHandler = extMethod('gai/content', 'contentHandler')
    contentId = extPromptHandler(inputData['text'], writetofile, inputData) if extPromptHandler else contentHandler(inputData['text'], writetofile, inputData)
    data['id'] = contentId

    # return 200 Success
    return success(data).stringify(ensure_ascii=False)

def _download(files:str|list[str], path:str, logger:logging.Logger) -> list[str]:
    downloads = []
    fs = []
    
    if files and isinstance(files, str):
        fs = files.split(';')
    if files and isinstance(files, list):
        fs = files
    if not fs:
        return downloads
    
    for url in fs:
        saveto = os.path.join(path, os.path.basename(url))
        if os.path.exists(saveto):
            continue
        if url.startswith('http://') or url.startswith('https://'):
            logger.debug(f'_download {url}, saveto {saveto}')
            try:
                filename, headers = urllib.request.urlretrieve(url, saveto)
                downloads.append(os.path.basename(filename))
            except Exception as e:
                logger.error(e)

    return downloads

def contentHandler(text:str, writetofile:bool=False, inputData:dict={}) -> int:
    ''' input content '''
    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore

    promptIdValue = str(inputData.get('promptId', ''))
    promptId = int(promptIdValue) if promptIdValue.isdigit() else None
    uploads = inputData['files'] if 'files' in inputData  else []
    downloads = []
    if uploads:
        downloads = _download(uploads, setting.downloads_path, logger)

    content_data = {
        'promptId': promptId,
        'text': text,
        'histCronId': inputData.get('cronId'),
        'histId': inputData.get('histId'),
        'histPromptId': inputData.get('promptId'),
    }
    sql, insert_params = table.insert('gaiContent', content_data)
    cu = db.execute(sql, insert_params)
    contentId  = cu.lastrowid if cu.lastrowid else 0
    cu.close()
    logger.debug(f'input, lastrowid:{contentId}, inputData:{inputData}, downloads:{downloads}')

    if downloads:
        json_downloads = json.dumps(downloads, ensure_ascii=False)
        sql, update_params = table.update('gaiContent', {'files': json_downloads}, where={'id': ('=', contentId)})
        cu = db.execute(sql, update_params)
        cu.close()

    if promptId:
        sql, query_params = table.select('gaiPrompt', cols=['quota', 'intervalExpr'], where={'id': ('=', promptId)})
        cu = db.execute(sql, query_params)
        prompt_row = cu.fetchone()
        cu.close()

        if prompt_row:
            new_quota = max(0, (prompt_row['quota'] or 0) - 1)
            enabled = 1 if new_quota > 0 else 0
            now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            prompt_update_data = {
                'quota': new_quota,
                'enabled': enabled,
                'lastContentId': contentId,
                'lastContentTime': now_str
            }
            if prompt_row['intervalExpr']:
                cu = db.execute("SELECT datetime('now', ?) AS schedTime", [prompt_row['intervalExpr']])
                row_sched = cu.fetchone()
                cu.close()
                if row_sched and row_sched['schedTime']:
                    prompt_update_data['schedTime'] = row_sched['schedTime']

            sql, update_params = table.update('gaiPrompt', prompt_update_data, where={'id': ('=', promptId)})
            cu = db.execute(sql, update_params)
            cu.close()

    if contentId and writetofile:
        publishId = publish(contentId)
        if publishId:
            now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            sql, update_params = table.update('gaiContent', {'publishTime': now_str, 'publishId': publishId}, where={'id': ('=', contentId)})
            cu = db.execute(sql, update_params)
            cu.close()

    return contentId