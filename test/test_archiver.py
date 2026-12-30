#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Licensed to the Apache Software Foundation (ASF) under one or more
# contributor license agreements.  See the NOTICE file distributed with
# this work for additional information regarding copyright ownership.
# The ASF licenses this file to You under the Apache License, Version 2.0
# (the "License"); you may not use this file except in compliance with
# the License.  You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# To be run as: python3 -m pytest test/test_archiver.py
# This ensures sys.path is set up correctly

import sys
import email.errors
import email.header
import email.utils
import pytest
from tools import archiver


@pytest.mark.parametrize("policy", [email.policy.default, email.policy.SMTPUTF8, email.policy.compat32])
def test_nested_angle_bracket_boundary(monkeypatch: pytest.MonkeyPatch, policy: email.policy.Policy) -> None:
    monkeypatch.setattr(archiver, "policy", policy)
    raw = (
        b'Content-Type: multipart/mixed; boundary="outer"\r\n\r\n'
        b'--outer\r\nContent-Type: multipart/mixed; boundary="<<001-3e1dcd5a-119e>>"\r\n\r\n'
        b'--<<001-3e1dcd5a-119e>>\r\nContent-Type: text/plain\r\n\r\nhello\r\n'
        b'--<<001-3e1dcd5a-119e>>\r\nContent-Type: application/octet-stream\r\n'
        b'Content-Transfer-Encoding: base64\r\n\r\nYWJj\r\n'
        b'--<<001-3e1dcd5a-119e>>--\r\n--outer--\r\n'
    )
    message = archiver.parse_message(raw)
    parts = [part for part in message.walk() if not part.is_multipart()]
    assert [part.get_payload(decode=True) for part in parts] == [b"hello", b"abc"]


def show(dict):
    for key in dict.keys():
        print("%s: %s" % (key, dict[key]))

def test_archiver_1():
    print("---------",file=sys.stderr)
    archie = archiver.Archiver(
        
    )
    list_override = 'a.b.c.d'
    private = False
    mlfile = open("test/resources/rfc2822-A5.eml","rb")
    message_raw = mlfile.read()
    message = email.message_from_bytes(message_raw, policy=email.policy.SMTPUTF8)
    json, contents, _msgdata, _irt, skipit = archie.compute_updates(
        list_override, private, message, message_raw
    )
    print("--json--")
    show(json)
    print("--contents--")
    print(contents)
    print("--_msgdata--")
    show(_msgdata)
    print("--_irt--")
    print(_irt)
    print("--skipit--")
    print(skipit)
