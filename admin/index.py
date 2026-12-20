#!/usr/bin/env python
# -*- coding:utf-8 -*-

import sqlite3, logging, json, mimetypes, os.path
from datetime import datetime

from bottle import Bottle, request, response, template, redirect
from beaker.session import Session

import inject
import py_dbtable_helper as table

from gai.publish import publish
from setting import totalPages, uploads_path, urlOfPart, uploads_urlpart, page_size
from utils import blog_mkdocs, init_mkdocs
from jsend import success, fail, error

admin = Bottle()

@admin.route('/') # type: ignore
def index():
    session:Session = request.session
    username = session['username'] if session.has_key('username') else ''
    jwt = session['jwt'] if session.has_key('jwt') else ''

    if username:
        return template('admin/index.htm', name=username, jwt=jwt,pageTitle='AdminPage')

    return redirect('/login/', code=403)

@admin.route('/topic/') # type: ignore
def topic_list(injector:inject.Injector):
    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore
    sql, params = table.select('gaiTopic', order={'id': 'DESC'})
    cu = db.execute(sql, params)
    rows = cu.fetchall()
    cu.close()

    return template('admin/topic_list.htm', pageTitle='TopicPage', topics=rows)

@admin.route('/topic/edit/', method=['HEAD', 'GET', 'POST', 'PUT', 'OPTIONS'] ) # type: ignore
def topic_edit(injector:inject.Injector):
    alert = {}
    params:dict = request.params # type: ignore
    id_ = int(params.get('id', '0'))
    row = {'id':'0', 'name':'', 'memo':''}
    tplfile = 'admin/topic_edit.htm'
    pageTitle = 'TopicPage'

    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore

    if request.method.upper() in ('HEAD', 'GET', 'OPTIONS') :
        if id_:
            sql, query_params = table.select('gaiTopic', where={'id': ('=', id_)})
            cu = db.execute(sql, query_params)
            one = cu.fetchone()
            cu.close()
            if one:
                row = one

        return template(tplfile, pageTitle=pageTitle, topic=row)

    if request.method.upper() in ('POST', 'PUT'):
        row['name'] = params.get('name', '')
        row['memo'] = params.get('memo', '')

        data = {'name': row['name'], 'memo': row['memo']}
        if int(id_) == 0:
            sql, insert_params = table.insert('gaiTopic', data)
            cu = db.execute(sql, insert_params)
            id_ = cu.lastrowid
            cu.close()
            alert['success'] = ['created topic: ' + str(id_)]
        else:
            sql, update_params = table.update('gaiTopic', data, where={'id': ('=', id_)})
            cu = db.execute(sql, update_params)
            cu.close()
            alert['success'] = ['updated topic: ' + str(id_)]

        return template('admin/topic_edit.htm', pageTitle=pageTitle, topic=row, alert=alert)


@admin.route('/instruct/') # type: ignore
def instruct_list(injector:inject.Injector):
    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore
    sql, params = table.select('gaiInstruction', order={'id': 'DESC'})
    cu = db.execute(sql, params)
    rows = cu.fetchall()
    cu.close()

    return template('admin/instruct_list.htm', pageTitle='InstructPage', instruct=rows)

@admin.route('/instruct/edit/', method=['HEAD', 'GET', 'POST', 'PUT', 'OPTIONS'] ) # type: ignore
def instruct_edit(injector:inject.Injector):
    alert = {}
    params:dict = request.params # type: ignore
    id_ = int(params.get('id', '0'))
    row = {'id':'0', 'name':'', 'text':'', 'config':'', 'memo':''}
    tplfile = 'admin/instruct_edit.htm'
    pageTitle = 'InstructPage'

    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore

    if request.method.upper() in ('HEAD', 'GET', 'OPTIONS'):
        if id_:
            sql, query_params = table.select('gaiInstruction', where={'id': ('=', id_)})
            cu = db.execute(sql, query_params)
            one = cu.fetchone()
            cu.close()
            if one:
                row = one

        return template(tplfile, pageTitle=pageTitle, instruct =row)

    if request.method.upper() in ('POST', 'PUT'):
        row['name'] = params.get('name', '')
        row['text'] = params.get('text', '')
        row['config'] = params.get('config', '')
        row['memo'] = params.get('memo', '')

        data = {'name': row['name'], 'text': row['text'], 'config': row['config'], 'memo': row['memo']}
        if int(id_) == 0:
            sql, insert_params = table.insert('gaiInstruction', data)
            cu = db.execute(sql, insert_params)
            id_ = cu.lastrowid
            cu.close()
            alert['success'] = ['created instruction: ' + str(id_)]
        else:
            sql, update_params = table.update('gaiInstruction', data, where={'id': ('=', id_)})
            cu = db.execute(sql, update_params)
            cu.close()
            alert['success'] = ['updated instruction: ' + str(id_)]

        return template(tplfile, pageTitle=pageTitle, instruct=row, alert=alert)


@admin.route('/directory/') # type: ignore
def directory_list(injector:inject.Injector):
    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore
    sql, params = table.select('gaiDirectory', order={'id': 'DESC'})
    cu = db.execute(sql, params)
    rows = cu.fetchall()
    cu.close()

    return template('admin/directory_list.htm', pageTitle='DirectoryPage', directories=rows)

@admin.route('/directory/edit/', method=['HEAD', 'GET', 'POST', 'PUT', 'OPTIONS'] ) # type: ignore
def directory_edit(injector:inject.Injector):
    alert = {}
    params:dict = request.params # type: ignore
    id_ = int(params.get('id', '0'))
    row = {'id':'0', 'name':'', 'path':'', 'tmpl':'default'}
    tplfile = 'admin/directory_edit.htm'
    pageTitle = 'DirectoryPage'

    tmpls = {'default':'mkdocs'}

    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore

    if request.method.upper() in ('HEAD', 'GET', 'OPTIONS'):
        if id_:
            sql, query_params = table.select('gaiDirectory', where={'id': ('=', id_)})
            cu = db.execute(sql, query_params)
            one = cu.fetchone()
            cu.close()
            if one:
                row = one

        return template(tplfile, pageTitle=pageTitle, directory=row, tmpls=tmpls)

    if request.method.upper() in ('POST', 'PUT'):
        row['name'] = params.get('name', '')
        row['path'] = params.get('path', '')
        row['tmpl'] = params.get('tmpl', '')

        valid = False
        path:str  = row['path']
        if not path.endswith(os.path.sep):
            path += os.path.sep
        logger.debug(f'/directory/edit/, path: {path}')
        if path.endswith(f'{os.path.sep}docs{os.path.sep}') and os.path.exists(os.path.expandvars(os.path.expanduser(path))):
            init_mkdocs(path)
            valid = True

        if valid:
            data = {'name': row['name'], 'path': row['path'], 'tmpl': row['tmpl']}
            if int(id_) == 0:
                sql, insert_params = table.insert('gaiDirectory', data)
                cu = db.execute(sql, insert_params)
                id_ = cu.lastrowid
                cu.close()
                alert['success'] = ['created directory: ' + str(id_)]
            else:
                sql, update_params = table.update('gaiDirectory', data, where={'id': ('=', id_)})
                cu = db.execute(sql, update_params)
                cu.close()
                alert['success'] = ['updated directory: ' + str(id_)]
        else:
            alert['danger'] = ['invalid mkdocs project path. ']

        return template(tplfile, pageTitle=pageTitle, directory=row, tmpls=tmpls, alert=alert)


@admin.route('/config/') # type: ignore
def config_list(injector:inject.Injector):
    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore
    sql, params = table.select('gaiConfig', order={'id': 'DESC'})
    cu = db.execute(sql, params)
    rows = cu.fetchall()
    cu.close()

    tplfile = 'admin/config_list.htm'
    pageTitle = 'ConfigPage'
    return template(tplfile, pageTitle=pageTitle, configs=rows)

@admin.route('/config/edit/', method=['HEAD', 'GET', 'POST', 'PUT', 'OPTIONS'] ) # type: ignore
def config_edit(injector:inject.Injector):
    alert = {}
    params:dict = request.params # type: ignore
    id_ = int(params.get('id', '0'))
    row = {'id':'0', 'type':'gentxt', 'name':'', 'text':''}
    tplfile = 'admin/config_edit.htm'
    pageTitle = 'ConfigPage'

    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore

    if request.method.upper() in ('HEAD', 'GET', 'OPTIONS'):
        if id_:
            sql, query_params = table.select('gaiConfig', where={'id': ('=', id_)})
            cu = db.execute(sql, query_params)
            one = cu.fetchone()
            cu.close()
            if one:
                row = one
        return template(tplfile, pageTitle=pageTitle, config =row)

    if request.method.upper() in ('POST', 'PUT'):
        row['type'] = params.get('type', '')
        row['name'] = params.get('name', '')
        row['text'] = params.get('text', '')

        data = {'type': row['type'], 'name': row['name'], 'text': row['text']}
        if int(id_) == 0:
            sql, insert_params = table.insert('gaiConfig', data)
            cu = db.execute(sql, insert_params)
            id_ = cu.lastrowid
            cu.close()
            alert['success'] = ['created config: ' + str(id_)]
        else:
            sql, update_params = table.update('gaiConfig', data, where={'id': ('=', id_)})
            cu = db.execute(sql, update_params)
            cu.close()
            alert['success'] = ['updated config: ' + str(id_)]

        return template(tplfile, pageTitle=pageTitle, config=row, alert=alert)


@admin.route('/prompt/') # type: ignore
def prompt_list(injector:inject.Injector):
    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore

    params:dict = request.params # type: ignore
    page = int(params.get('page', '1')) # current page
    type = params.get('type', '') # search type
    keyword = params.keyword # type: ignore # search keyword
    logger.debug(f'page: {page}, type: {type}, keyword: {keyword}')

    where_cond = {}
    if type and keyword:
        where_cond[type] = ('LIKE', f'%{keyword}%')

    totalRecords = 0
    pages:int = 0
    sql, query_params = table.select('gaiPrompt', cols=['count(*) AS total'], where=where_cond if where_cond else None)
    logger.debug(f'{sql}, params: {query_params}')
    cu = db.execute(sql, query_params)
    row = cu.fetchone()
    totalRecords = row['total'] if row else 0
    if totalRecords > 0:
        pages = totalPages(totalRecords, page_size)

    offset = (page - 1) * page_size
    sql, query_params = table.select('gaiPrompt', where=where_cond if where_cond else None, order={'id': 'DESC'}, limit=(offset, page_size))
    logger.debug(f'{sql}, params: {query_params}')
    cu = db.execute(sql, query_params)
    rows = cu.fetchall()
    cu.close()

    tplfile = 'admin/prompt_list.htm'
    pageTitle = 'PromptPage'
    return template(tplfile, pageTitle=pageTitle, prompts=rows, page=page, pages=pages, type=type, keyword=keyword)

@admin.route('/prompt/edit/', method=['HEAD', 'GET', 'POST', 'PUT', 'OPTIONS'] ) # type: ignore
def prompt_edit(injector:inject.Injector):
    alert = {}
    params:dict = request.params # type: ignore
    id_ = int(params.get('id', '0'))
    row = {'id':0, 'enabled':1, 'isShowInContent':0, 'quota':10, 'intervalId':'2', 'topicId':'', 'configId':'', 'instId':'', 'dirId':'', 'type':'gentxt', 'text':'', 'memo':'', 'files':''}
    tplfile = 'admin/prompt_edit.htm'
    pageTitle = 'PromptPage'

    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore

    intervals = _option(db, 'gaiInterval')
    topics = _option(db, 'gaiTopic')
    configs = _option(db, 'gaiConfig')
    instructions = _option(db, 'gaiInstruction')
    paths = _option(db, 'gaiDirectory')

    if request.method.upper() in ('HEAD', 'GET', 'OPTIONS'):
        if id_:
            sql, query_params = table.select('gaiPrompt', where={'id': ('=', id_)})
            cu = db.execute(sql, query_params)
            one = cu.fetchone()
            cu.close()
            if one:
                row = one
        return template(tplfile, pageTitle=pageTitle, prompt =row, topics=topics, intervals=intervals, configs=configs, instructions=instructions, paths=paths)

    if request.method.upper() in ('POST', 'PUT'):
        for key in row.keys():
            row[key] = params.get(key, '')
        logger.debug(f'save row: {row}')

        prompt_data = {
            'enabled': int(row['enabled']) if str(row['enabled']).isdigit() else 1,
            'isShowInContent': int(row['isShowInContent']) if str(row['isShowInContent']).isdigit() else 0,
            'quota': int(row['quota']) if str(row['quota']).isdigit() else 10,
            'intervalId': int(row['intervalId']) if str(row['intervalId']).isdigit() else None,
            'topicId': int(row['topicId']) if str(row['topicId']).isdigit() else None,
            'configId': int(row['configId']) if str(row['configId']).isdigit() else None,
            'instId': int(row['instId']) if str(row['instId']).isdigit() else None,
            'dirId': int(row['dirId']) if str(row['dirId']).isdigit() else None,
            'type': row['type'],
            'text': row['text'],
            'memo': row['memo']
        }

        # Sync redundant fields
        if prompt_data['intervalId']:
            sql, p = table.select('gaiInterval', where={'id': ('=', prompt_data['intervalId'])})
            cu = db.execute(sql, p)
            it = cu.fetchone()
            cu.close()
            if it:
                prompt_data['intervalExpr'] = it['expr']
                prompt_data['intervalName'] = it['name']
                cu = db.execute("SELECT datetime('now', ?) AS schedTime", [it['expr']])
                sched_row = cu.fetchone()
                cu.close()
                prompt_data['schedTime'] = sched_row['schedTime'] if sched_row else None
            else:
                prompt_data['intervalExpr'] = None
                prompt_data['intervalName'] = None
        else:
            prompt_data['intervalId'] = 0
            prompt_data['intervalExpr'] = None
            prompt_data['intervalName'] = None

        if prompt_data['topicId']:
            sql, p = table.select('gaiTopic', where={'id': ('=', prompt_data['topicId'])})
            cu = db.execute(sql, p)
            tp = cu.fetchone()
            cu.close()
            prompt_data['topicName'] = tp['name'] if tp else None
        else:
            prompt_data['topicId'] = 0
            prompt_data['topicName'] = None

        if prompt_data['configId']:
            sql, p = table.select('gaiConfig', where={'id': ('=', prompt_data['configId'])})
            cu = db.execute(sql, p)
            cfg = cu.fetchone()
            cu.close()
            if cfg:
                prompt_data['configName'] = cfg['name']
                prompt_data['configText'] = cfg['text']
            else:
                prompt_data['configName'] = None
                prompt_data['configText'] = None
        else:
            prompt_data['configId'] = None
            prompt_data['configName'] = None
            prompt_data['configText'] = None

        if prompt_data['instId']:
            sql, p = table.select('gaiInstruction', where={'id': ('=', prompt_data['instId'])})
            cu = db.execute(sql, p)
            ins = cu.fetchone()
            cu.close()
            if ins:
                prompt_data['instName'] = ins['name']
                prompt_data['instText'] = ins['text']
                prompt_data['instConfig'] = ins['config']
            else:
                prompt_data['instName'] = None
                prompt_data['instText'] = None
                prompt_data['instConfig'] = None
        else:
            prompt_data['instId'] = None
            prompt_data['instName'] = None
            prompt_data['instText'] = None
            prompt_data['instConfig'] = None

        if prompt_data['dirId']:
            sql, p = table.select('gaiDirectory', where={'id': ('=', prompt_data['dirId'])})
            cu = db.execute(sql, p)
            d = cu.fetchone()
            cu.close()
            if d:
                prompt_data['dirName'] = d['name']
                prompt_data['dirPath'] = d['path']
                prompt_data['dirTmpl'] = d['tmpl']
            else:
                prompt_data['dirName'] = None
                prompt_data['dirPath'] = None
                prompt_data['dirTmpl'] = None
        else:
            prompt_data['dirId'] = None
            prompt_data['dirName'] = None
            prompt_data['dirPath'] = None
            prompt_data['dirTmpl'] = None

        if id_ == 0:
            sql, insert_params = table.insert('gaiPrompt', prompt_data)
            cu = db.execute(sql, insert_params)
            id_ = cu.lastrowid
            cu.close()
            alert['success'] = ['created prompt: ' + str(id_)]
        else:
            sql, update_params = table.update('gaiPrompt', prompt_data, where={'id': ('=', id_)})
            cu = db.execute(sql, update_params)
            cu.close()
            alert['success'] = ['updated prompt: ' + str(id_)]

        # TODO: files
        return template(tplfile, pageTitle=pageTitle, prompt=row, alert=alert, intervals=intervals, topics=topics, configs=configs, instructions=instructions, paths=paths)

def _option(db:sqlite3.Connection, tableName:str) ->dict:
    option = {}
    sql, params = table.select(tableName, cols=['id', 'name'], order={'name': 'ASC'})
    cu = db.execute(sql, params)
    rows = cu.fetchall()
    cu.close()
    for row in rows:
        option[row['id']] = row['name']

    return option

@admin.route('/prompt/files/<id:int>', method=['HEAD', 'GET', 'POST', 'PUT', 'OPTIONS'] ) # type: ignore
def prompt_files(injector:inject.Injector, id:int):
    ''' files of prompt, new or delete'''
    alert = {}
    params:dict = request.params # type: ignore
    id_ = id
    files:list[str] = []
    urlfiles:list[str] = []
    tplfile = 'admin/prompt_files.htm'
    pageTitle = 'FilePage'
    urlbase = request.urlparts.scheme+'://'+request.urlparts.netloc # type: ignore
    # imgfile = urlOfPart('abc.jpg', uploads_urlpart, urlbase)

    if id_ == 0:
        alert['warning'] = ['prompt not found: ' + str(id_)]
        return template(tplfile, pageTitle=pageTitle, id_=id_, files=files, urlfiles=urlfiles, alert=alert)

    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore

    sql, params = table.select('gaiPrompt', cols=['files'], where={'id': ('=', id_)})
    cu = db.execute(sql, params)
    row = cu.fetchone()
    cu.close()

    if row and row['files']:
        files = json.loads(row['files'])

    # load prompt files, or delete after load
    if request.method.upper() in ('HEAD', 'GET', 'OPTIONS'):
        delete = params.get('delete', '')
        index = params.get('index', '')
        if delete and index.isdigit():
            filename = files[int(index)]
            logger.debug(f'request index:{index}, delete: {delete}')

            del files[int(index)]
            jsonfiles = json.dumps(files, ensure_ascii=False)
            sql, update_params = table.update('gaiPrompt', {'files': jsonfiles}, where={'id': ('=', id_)})
            cu = db.execute(sql, update_params)
            cu.close()

            localfile = os.path.join(uploads_path, filename)
            if os.path.exists(localfile):
                os.remove(localfile)
                logger.debug(f'remove file: {localfile}')
            alert['success'] = ['deleted file: ' + filename]

        if files:
            urlfiles = [urlOfPart(filename, uploads_urlpart, urlbase) for filename in files ]
        return template(tplfile, pageTitle=pageTitle, id_=id_, files = files, urlfiles=urlfiles, alert=alert)

    # new prompt file, upload
    if request.method.upper() in ('POST', 'PUT'):
        upload     = request.files.get('upload') # type: ignore
        if upload:
            # print(vars(upload))
            filename = os.path.basename(upload.raw_filename)
            logger.debug(f'upload file: {filename}')
            content_type:str = upload.content_type.lower()
            if not content_type:
                content_type, _ = mimetypes.guess_type(filename) # type: ignore
            # allow image, video, audio, pdf
            if content_type.startswith('image') or content_type.startswith('video') or content_type.startswith('audio') or content_type.startswith('application/pdf'):
                save_file = os.path.join(uploads_path, filename)
                upload.save(save_file, overwrite=True) # appends upload.filename automatically

                files.append(filename)
                jsonfiles = json.dumps(files, ensure_ascii=False) # ensure_ascii=False, not escape unicode, eg. chinese
                sql, update_params = table.update('gaiPrompt', {'files': jsonfiles}, where={'id': ('=', id_)})
                cu = db.execute(sql, update_params)
                cu.close()
                alert['success'] = ['uploaded file: ' + filename]
            else:
                alert['danger'] = ['file type not supported: ' + filename]

        if files:
            urlfiles = [urlOfPart(filename, uploads_urlpart, urlbase) for filename in files ]
        return template(tplfile, pageTitle=pageTitle,  id_=id_, files=files, urlfiles=urlfiles, alert=alert)


@admin.route('/content/') # type: ignore
def content_list(injector:inject.Injector):
    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore

    params:dict = request.params # type: ignore
    page = int(params.get('page', '1')) # current page

    topicId = int(params.get('topicId', '0')) # search topic
    dirId = int(params.get('dirId', '0')) # search directory
    logger.debug(f'page: {page}, topicId: {topicId}, dirId: {dirId}')

    where_cond = {}
    if topicId > 0:
        where_cond['topicId'] = ('=', topicId)
    if dirId > 0:
        where_cond['dirId'] = ('=', dirId)

    totalRecords = 0
    pages:int = 0
    sql, query_params = table.select('gaiContentWithPrompt', cols=['count(*) AS total'], where=where_cond if where_cond else None)
    logger.debug(f'{sql}, params: {query_params}')
    cu = db.execute(sql, query_params)
    row = cu.fetchone()
    totalRecords = row['total'] if row else 0
    if totalRecords > 0:
        pages = totalPages(totalRecords, page_size)

    offset = (page - 1) * page_size
    sql, query_params = table.select('gaiContentWithPrompt', where=where_cond if where_cond else None, order={'id': 'DESC'}, limit=(offset, page_size))
    logger.debug(f'{sql}, params: {query_params}')
    cu = db.execute(sql, query_params)
    rows = cu.fetchall()
    cu.close()

    topics = _option(db, 'gaiTopic')
    paths = _option(db, 'gaiDirectory')

    tplfile = 'admin/content_list.htm'
    pageTitle = 'ContentPage'
    return template(tplfile, pageTitle=pageTitle, contents=rows, page=page, pages=pages, topics=topics, paths=paths, topicId=topicId, dirId=dirId)


@admin.route('/content/view/<id:int>', method=['HEAD', 'GET', 'POST', 'PUT', 'OPTIONS']) # type: ignore
def content_view(injector:inject.Injector, id:int):
    params:dict = request.params # type: ignore
    id_ = id

    row = {'id':id_, 'promptId':'', 'promptText':'', 'promptFiles':'', 'text':'', 'files':''}
    tplfile = 'admin/content_view.htm'
    pageTitle = 'ViewPage'

    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore

    one = None
    if id_:
        sql, query_params = table.select('gaiContentWithPrompt', where={'id': ('=', id_)})
        cu = db.execute(sql, query_params)
        one = cu.fetchone()
        cu.close()

    if one:
        row['promptId'] = one['promptId']
        row['promptText'] = one['promptText']
        row['promptFiles'] = one['promptFiles']
        row['text'] = one['text']
        row['files'] = one['files']

    return template(tplfile, pageTitle=pageTitle, content =row)

@admin.route('/content/delete/<id:int>', method=['GET', 'POST']) # type: ignore
def content_delete(injector:inject.Injector, id:int):
    db = injector.get_instance(sqlite3.Connection) # type: ignore
    logger = injector.get_instance(logging.Logger) # type: ignore

    params:dict = request.params # type: ignore
    id_ = id
    if id_ == 0:
        response.status = 400
        return error('invalid content id').stringify(ensure_ascii=False)

    deleted = False
    cursor = db.cursor()
    try:
        cursor.execute('BEGIN TRANSACTION')
        sql1, p1 = table.delete('gaiPublishAttachment', where={'contentId': ('=', id_)})
        sql2, p2 = table.delete('gaiPublish', where={'contentId': ('=', id_)})
        sql3, p3 = table.delete('gaiContent', where={'id': ('=', id_)})
        cursor.execute(sql1, p1)
        cursor.execute(sql2, p2)
        cursor.execute(sql3, p3)
        cursor.execute('END TRANSACTION')
        db.commit()
        deleted = True
    except Exception as e:
        logger.error(f'content_delete error: {e}')
        db.rollback()
    finally:
        cursor.close()

    data = {'contentId': id_, 'deleted': deleted}
    return success(data).stringify(ensure_ascii=False)


@admin.route('/content/publish/<id:int>', method=['HEAD', 'GET', 'POST', 'PUT', 'OPTIONS']) # type: ignore
def content_publish(injector:inject.Injector, id:int):
    # db = injector.get_instance(sqlite3.Connection) # type: ignore
    # logger = injector.get_instance(logging.Logger) # type: ignore

    params:dict = request.params # type: ignore
    id_ = id
    if id_ == 0:
        response.status = 400
        return error('invalid content id').stringify(ensure_ascii=False)

    reWrite = True if params.get('reWrite', '') else False
    publishId = publish(id_, reWrite)
    if not publishId:
        response.status = 500
        return error('publish failed').stringify(ensure_ascii=False)

    data = {'contentId': id_, 'publishId': publishId, 'reWrite': reWrite}
    # return 200 Success
    return success(data).stringify(ensure_ascii=False)