from bson import ObjectId
from flask import Flask, jsonify, request
from jsonschema import validate
import  os, config
from pymongo import MongoClient


path_base:str = os.path.dirname(os.path.abspath(__file__))

client =  MongoClient(config. MONGODB_CONNECTION_STRING)
db = client['python2b']


application = Flask(__name__)

@application.route("/")
def hello_world():
    return "<h1>Hola Mundo!</h1>"

@application.route("/saludar/<string:nombre>/<string:apellido>", methods=['GET'])
def saludar(nombre, apellido):
    result = {'message': f'Hola {nombre}!', 'method': request.method}
    return jsonify(result), 200

@application.route("/saludar", methods=['POST'])
def saludarPost():
    result = {'message': 'Hola Yo!', 'method': request.method}
    return jsonify(result), 200


@application.route('/users', methods=['GET'])
def get_usuarios():
    filter:dict ={}
    projection:dict={
        '_id': {'$toString':'$_id'},
        'username': 1
    }
    users = db.users.find(filter , projection).to_list()
    return jsonify(users), 200

@application.route('/users', methods=['POST'])
def crear_usuario():
    try:
        data:dict = request.get_json()

        schema:dict = {
            "$schema": "http://json-schema.org",
            "type": "object",
            "properties": {
                "username": { "type": "string", "minLength": 3 },
                "password": { "type": "string" }
            },
            "required": ["username", "password"],
            "additionalProperties": False
        }
        validate(instance=data, schema=schema)
        
        result = db.users.insert_one(data)
        if not result.inserted_id:
            return'',400
        return jsonify({'result': 'OK', 'id': str(result.inserted_id)}), 201
    except Exception as e:
        print(e)
        return '', 400


@application.route('/users/<string:id>', methods=['GET'])
def get_usuario(id:str):
    filter:dict = {
        '_id':ObjectId(id)
    }
    projection:dict ={
        '_id':{'$toString':'$_id'},
        'username': 1,
        'password': 1
    }
    user = db.users.find_one(filter , projection)
    if not user :
        return '',404
    return jsonify(user), 200


@application.route('/users/<string:id>', methods=['DELETE'])
def borrar_usuario(id:str):
    try:
        filter:dict ={
            '_id': ObjectId(id)
        }
        result = db.users.delete_one(filter)
        if result.deleted_count == 1:
            return jsonify({'result': 'OK'}), 200
        return '', 404
    except Exception:
        return '', 400


@application.route('/users/<string:id>', methods=['PUT'])
def modificar_usuario(id:str):
    try:
        data:dict = request.get_json()
        schema:dict = {
                "$schema": "http://json-schema.org",
                "type": "object",
                "properties": {
                    "username": { "type": "string", "minLength": 3 },
                    "password": { "type": "string" }
                },
                "additionalProperties": False
            }
        validate(instance=data, schema=schema)
        filter:dict = {
            '_id': ObjectId(id)
        }
        update:dict={
            '$set':data
        }
        result = db.user.update_one(filter,update)
        if result.matched_count == 1:
            return jsonify({'result': 'OK'}), 200
        return ',404'
    except Exception as e:
        print(e)
        return '', 404

if __name__ == '__main__':
    application.run(debug=True, host='0.0.0.0')