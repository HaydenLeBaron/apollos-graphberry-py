#!/bin/bash
source .virtualenv/bin/activate && uvicorn main:app --reload --port 8000
