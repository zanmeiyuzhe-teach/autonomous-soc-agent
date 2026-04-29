"""API v1蓝图"""
from flask import Blueprint

api_v1_blueprint = Blueprint("api_v1", __name__)

from app.api.v1.alerts import *
from app.api.v1.analysis import *
from app.api.v1.playbooks import *
from app.api.v1.incidents import *
from app.api.v1.pipeline import *
from app.api.v1.dashboard import *
from app.api.v1.config_api import *