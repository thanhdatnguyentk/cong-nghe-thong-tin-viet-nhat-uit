import os
import tempfile
import shutil
import json
import subprocess
from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import List
from git import Repo

app = FastAPI()

