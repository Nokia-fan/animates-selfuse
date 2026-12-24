"""Offline reservation ledger for an explicitly approved, text-only QA comparison.

Does not read a key or send a request. Call reserve once BEFORE each dispatch,
including greeting and retry. Never refund a timeout: the provider may bill it.
"""
import sqlite3
from pathlib import Path
from contextlib import closing

MODEL = 'deepseek-v4.1-flash'
REQUEST_LIMIT = 80
# Beijing peak rates: CNY 2 input / 8 output per million. Leave 10% margin.
MICROYUAN_LIMIT = 900_000


def init(path):
    Path(path).touch(exist_ok=False)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('CREATE TABLE reservations(id INTEGER PRIMARY KEY, micros INTEGER NOT NULL)')


def reserve(path, body):
    permitted = {'model','messages','max_tokens','stream','temperature','enable_thinking'}
    if (set(body) - permitted or body.get('model') != MODEL
            or body.get('enable_thinking') is not False or body.get('stream') is not True):
        raise ValueError('only the fixed non-thinking text model is eligible')
    size = body.get('max_tokens')
    if type(size) is not int or not 1 <= size <= 256:
        raise ValueError('output limit required')
    messages = body.get('messages')
    if type(messages) is not list or not 1 <= len(messages) <= 16:
        raise ValueError('invalid messages')
    # Conservative estimate for byte-based text tokenization with extra space
    # for role/template tokens. This is not a vendor token or billing counter.
    bound = 512
    for msg in messages:
        if (type(msg) is not dict or set(msg) != {'role','content'} or
                msg['role'] not in ('system','assistant','user') or type(msg['content']) is not str):
            raise ValueError('only plain text messages allowed')
        bound += 64 + len(msg['content'].encode('utf8'))
    cost = 2 * bound + 8 * size
    uri = Path(path).resolve().as_uri() + '?mode=rw'
    with closing(sqlite3.connect(uri,uri=True,timeout=30)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        n,spent = db.execute('SELECT count(*),coalesce(sum(micros),0) FROM reservations').fetchone()
        if n >= REQUEST_LIMIT or spent + cost > MICROYUAN_LIMIT:
            raise ValueError('QA request or cost limit reached')
        db.execute('INSERT INTO reservations(micros) VALUES (?)',(cost,))
        return n+1,spent+cost
