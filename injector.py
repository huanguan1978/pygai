
import logging, logging.config
import sqlite3
import inject

from google import genai
from setting import app_setting
from seckey import decrypt

logging.config.fileConfig('./config/logging.ini')
loggerName = app_setting.get('logging.name')
logger = logging.getLogger(loggerName)
logger.debug(f'loggerName: {loggerName}')

def _deKey(seckey:str) -> str:
    return decrypt(seckey)

def _googleai_seckey() ->str:
  sec_key = app_setting.get('googleai.seckey')
  api_key = app_setting.get('googleai.apikey')
  return _deKey(sec_key) if len(sec_key)>0 else api_key

def inject_logger(binder:inject.Binder):
  binder.bind(logging.Logger, logger)
  binder.bind('logger', logger)  

def inject_genai_client(binder:inject.Binder):
  # project = app_setting.get('vertexai.project')
  # location = app_setting.get('vertexai.location')
  # vertex_client = genai.Client(vertexai=True, project=project, location=location)
  # logger.debug(f'vertexai: project:{project}, location:{location}')
  # binder.bind('vertex_client', vertex_client)

  apikey = _googleai_seckey()
  gemini_client = genai.Client(api_key=apikey)
  # logger.debug(f'geminiai: apikey:{apikey}')
  binder.bind(genai.Client, gemini_client)  
  binder.bind('gemini_client', gemini_client)

def inject_database(binder:inject.Binder):
  dbfile:str = app_setting.get('db.dbfile')
  logger.debug(f'dbfile: {dbfile}')
  db = sqlite3.connect(dbfile, autocommit=True)
  db.row_factory = sqlite3.Row
  binder.bind(sqlite3.Connection, db)


def inject_pygai_config(binder:inject.Binder):
  inject_logger(binder)
  inject_genai_client(binder)
  inject_database(binder)

inject_pygai = inject.configure(inject_pygai_config, once=True, bind_in_runtime=False)
injector:inject.Injector = inject_pygai

"""
print(dir(injector))
gm_flash = injector.get_instance('gm_flash')
print(gm_flash)
"""