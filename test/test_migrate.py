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

import multiprocessing
from typing import Any

import pytest

from tools import migrate


def count_only(client: Any, value: int) -> None:
    """Exercise the queue without issuing any Elasticsearch requests."""
    assert client is not None
    assert value in (1, 2)


def test_spawn_workers(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(migrate, "multiprocessing", multiprocessing.get_context("spawn"))
    url = "http://127.0.0.1:9200"
    processor = migrate.MultiDocProcessor(url, url, count_only, num_processes=2)
    try:
        processor.feed(1)
        processor.feed(2)
        processor.stop()
        assert [worker.exitcode for worker in processor.processes] == [0, 0]
        assert processor.processed.value == 2
    finally:
        processor.manager.shutdown()
