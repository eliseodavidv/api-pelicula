import boto3
import uuid
import os
import json

def lambda_handler(event, context):
    """
    Lambda handler para crear películas con logs estandarizados
    Formato de log: {"tipo": "INFO/ERROR", "log_datos": {...}}
    """
    
    try:
        # === LOG 1: Entrada recibida ===
        log_entrada = {
            "tipo": "INFO",
            "log_datos": {
                "descripcion": "Evento recibido",
                "event": event
            }
        }
        print(json.dumps(log_entrada))
        
        # Extraer datos del evento
        tenant_id = event['body']['tenant_id']
        pelicula_datos = event['body']['pelicula_datos']
        nombre_tabla = os.environ["TABLE_NAME"]
        
        # === LOG 2: Datos extraídos correctamente ===
        log_extraccion = {
            "tipo": "INFO",
            "log_datos": {
                "descripcion": "Datos extraídos correctamente",
                "tenant_id": tenant_id,
                "pelicula_datos": pelicula_datos,
                "tabla": nombre_tabla
            }
        }
        print(json.dumps(log_extraccion))
        
        # Proceso: Generar UUID y preparar película
        uuidv4 = str(uuid.uuid4())
        pelicula = {
            'tenant_id': tenant_id,
            'uuid': uuidv4,
            'pelicula_datos': pelicula_datos
        }
        
        # === LOG 3: Película preparada ===
        log_preparacion = {
            "tipo": "INFO",
            "log_datos": {
                "descripcion": "Película preparada para inserción",
                "uuid_generado": uuidv4,
                "pelicula": pelicula
            }
        }
        print(json.dumps(log_preparacion))
        
        # Insertar en DynamoDB
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(nombre_tabla)
        response = table.put_item(Item=pelicula)
        
        # === LOG 4: Película insertada exitosamente ===
        log_exito = {
            "tipo": "INFO",
            "log_datos": {
                "descripcion": "Película insertada exitosamente en DynamoDB",
                "tenant_id": tenant_id,
                "uuid": uuidv4,
                "pelicula": pelicula,
                "dynamodb_response": str(response)
            }
        }
        print(json.dumps(log_exito))
        
        # Salida exitosa
        return {
            'statusCode': 200,
            'pelicula': pelicula,
            'response': response
        }
        
    except KeyError as ke:
        # === LOG ERROR: Campo faltante ===
        log_error_key = {
            "tipo": "ERROR",
            "log_datos": {
                "descripcion": "Error: Campo requerido faltante",
                "error_tipo": "KeyError",
                "campo_faltante": str(ke),
                "mensaje_error": f"El campo {str(ke)} no fue encontrado en el evento",
                "event_recibido": event
            }
        }
        print(json.dumps(log_error_key))
        
        return {
            'statusCode': 400,
            'error': 'Bad Request',
            'mensaje': f'Campo requerido faltante: {str(ke)}'
        }
        
    except Exception as e:
        # === LOG ERROR: Error general ===
        log_error_general = {
            "tipo": "ERROR",
            "log_datos": {
                "descripcion": "Error inesperado durante la ejecución",
                "error_tipo": type(e).__name__,
                "mensaje_error": str(e),
                "event_recibido": event
            }
        }
        print(json.dumps(log_error_general))
        
        return {
            'statusCode': 500,
            'error': 'Internal Server Error',
            'mensaje': str(e)
        }
