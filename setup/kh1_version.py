# SPDX-License-Identifier: MIT
"""Pure CIA title-version arithmetic; no media, network or OS operations."""
import re
TITLE_ID = '000400000E174200'
KNOWN_LOCAL_HIGHWATER = 0x40d  # observed exact local packages; refresh before final freeze
MINIMUM_PLANNED_BETA = KNOWN_LOCAL_HIGHWATER + 1

def encode(version):
    if not isinstance(version,str) or not re.fullmatch(r'(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)',version):
        raise ValueError('Expected canonical major.minor.micro')
    a,b,c=map(int,version.split('.'))
    if not (0<=a<=63 and 0<=b<=63 and 0<=c<=15):
        raise ValueError('Title version out of bounds')
    return a<<10 | b<<4 | c

def decode(value):
    if type(value) is not int or not 0<=value<=0xffff:
        raise ValueError('Invalid title version')
    return f'{value>>10}.{(value>>4)&63}.{value&15}'

def public_version(version, previous):
    """The public 0.9.x line is versioned apart from the private 1.x builds."""
    value,prior=encode(version),encode(previous)
    if not encode('0.9.0')<=prior<value<encode('1.0.0'):
        raise ValueError('A public beta must directly follow a published 0.x version')
    return value

def beta_version(version, observed_highwater=KNOWN_LOCAL_HIGHWATER):
    value=encode(version)
    if type(observed_highwater)is not int or not KNOWN_LOCAL_HIGHWATER<=observed_highwater<0xffff:
        raise ValueError('Refresh and record actual previous title versions')
    if value<=observed_highwater:
        raise ValueError('Beta title version must exceed every verified prior normal package')
    return value
