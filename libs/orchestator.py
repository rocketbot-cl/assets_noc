# coding: utf-8
"""
Rocketbot Orchestrator
~~~~~~~~~~~~~~~~~~~~~

Class to controlle Rocketbot Orquestator

"""
__version__ = '0.1.0'
__author__ = 'Danilo Toro <danilo.toro@rocketbot.com'

import configparser
import math
import requests


DEFAULT_CONNECT_TIMEOUT = 30
DEFAULT_READ_TIMEOUT = 300
GET_READ_TIMEOUT = 60

def request(method, url, timeout=None, **kwargs):
    if timeout in (None, ""):
        timeout = (DEFAULT_CONNECT_TIMEOUT,
                   GET_READ_TIMEOUT if method.upper() == "GET" else DEFAULT_READ_TIMEOUT)
    else:
        message = "El timeout debe ser un número finito mayor que 0 segundos."
        try:
            values = timeout if isinstance(timeout, (tuple, list)) else (timeout, timeout)
            if len(values) != 2:
                raise ValueError
            timeout = tuple(float(value) for value in values)
        except (TypeError, ValueError, OverflowError):
            raise ValueError(message)
        if not all(math.isfinite(value) and value > 0 for value in timeout):
            raise ValueError(message)

    try:
        return requests.request(method, url, timeout=timeout, **kwargs)
    except requests.exceptions.ConnectTimeout:
        raise Exception(f"Could not connect within {timeout[0]:g} seconds.")
    except requests.exceptions.ReadTimeout:
        raise Exception(f"Server did not respond within {timeout[1]:g} seconds.")
    except requests.exceptions.ConnectionError as error:
        raise Exception(f"Connection error: {error}")


class OrchestatorCommon:

    def __init__(self, server=None, user=None, password=None, ini_path=None, apikey=None,
                 timeout_opcional=None):
        self.server = server
        self.apikey = apikey
        self.user = user
        self.password = password
        self.timeout_opcional = timeout_opcional
        self.headers = {
            'FORM': {'content-type': 'application/x-www-form-urlencoded'},
            'JSON': {'content-type': 'application/json'}
        }

        if ini_path:
            self.read_ini(ini_path)

    def request(self, method, endpoint, data, headers, files=None):
        url = self.server + endpoint
        response = request(
            method, url, timeout=self.timeout_opcional,
            data=data, headers=headers, files=files)
        response = response.json()
        if "data" in response:
            return response['data']

        if response["success"]:
            return response["success"]

        raise Exception(response["message"])

    def get_authorization_token(self, server=None, user=None, password=None, ini_path=None):
        if server:
            self.server = server

        if ini_path:
            self.read_ini(ini_path)

        if self.apikey:
            return self.apikey

        if self.server is None:
            raise Exception("The orchestrator url is not in the configuration file or has not been entered")

        if user is not None:
            user = self.user
        if password is not None:
            self.password = password

        data = {'email': self.user, 'password': self.password}

        self.apikey = self.request("post", "/api/auth/login", data,
                                   headers=self.headers['FORM'])
        return self.apikey

    def read_ini(self, ini_path):
        config = configparser.ConfigParser()
        config.read(ini_path)
        self.user = config.get('USER', 'user')
        self.password = config.get('USER', 'password')

        self.instance = config.get('USER', 'key')
        self.server = config.get('NOC', 'server')
        try:
            self.apikey = config.get('USER', 'apiKey')
        except ValueError:
            pass

    
