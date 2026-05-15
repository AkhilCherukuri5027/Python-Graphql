# import os
# import json
# from flask import Flask
# from flask_graphql import GraphQLView
# from graphene import ObjectType, String, Schema


# def traverse_and_consolidate(leaf_folder):
#     consolidated_data = {}

#     # Traverse from leaf folder to root
#     current_folder = os.path.abspath(leaf_folder)
#     while current_folder:
#         input_file = os.path.join(current_folder, "input.json")
#         if os.path.exists(input_file):
#             with open(input_file, "r") as file:
#                 current_data = json.load(file)
#                 # Merge current data into the consolidated data
#                 consolidated_data = merge_data(consolidated_data, current_data)

#         # Move to the parent directory
#         parent_folder = os.path.dirname(current_folder)
#         if current_folder == parent_folder:  # Root folder reached
#             break
#         current_folder = parent_folder

#     # Save the consolidated data as output.json in the leaf folder
#     output_file = os.path.join(leaf_folder, "output.json")
#     with open(output_file, "w") as file:
#         json.dump(consolidated_data, file, indent=4)
#     # return consolidated_data
#     return output_file
    

# def merge_data(child_data, parent_data):
#     """
#     Merge parent_data into child_data, adding any missing fields from parent_data.
#     """
#     if not child_data:
#         return parent_data

#     merged_data = {}
#     for key, value in parent_data.items():
#         if key in child_data:
#             # If both are lists, merge lists by ID
#             if isinstance(value, list) and isinstance(child_data[key], list):
#                 merged_data[key] = merge_records(child_data[key], value)
#             # If both are dictionaries, merge dictionaries recursively
#             elif isinstance(value, dict) and isinstance(child_data[key], dict):
#                 merged_data[key] = merge_data(child_data[key], value)
#             # Use child data for non-list, non-dict values
#             else:
#                 merged_data[key] = child_data[key]
#         else:
#             # Add missing keys from parent data
#             merged_data[key] = value

#     # Include remaining keys from child data
#     for key, value in child_data.items():
#         if key not in merged_data:
#             merged_data[key] = value

#     return merged_data


# def merge_records(child_records, parent_records):
#     """
#     Merge lists of records (e.g., "records") by matching on 'id'.
#     """
#     merged_records = []
#     parent_dict = {record.get("id"): record for record in parent_records}

#     for child_record in child_records:
#         # Merge child record with parent record of the same ID
#         merged_record = parent_dict.get(child_record.get("id"), {}).copy()
#         merged_record.update(child_record)
#         merged_records.append(merged_record)

#     # Add records from parent that are missing in child
#     child_ids = {record.get("id") for record in child_records}
#     for parent_record in parent_records:
#         if parent_record.get("id") not in child_ids:
#             merged_records.append(parent_record)

#     return merged_records


# # GraphQL API Implementation
# class Query(ObjectType):
#     consolidate = String(leaf_folder=String(required=True))

#     def resolve_consolidate(self, info, leaf_folder):
#         try:
#             # consolidated_data = traverse_and_consolidate(leaf_folder)
#             # return json.dumps(consolidated_data, indent=4)
#             output_file = traverse_and_consolidate(leaf_folder)
#             return f"Successfully downloaded at (path: {output_file})"
#         except Exception as e:
#             return str(e)


# app = Flask(__name__)

# @app.route('/')
# def home():
#     return 'Welcome to the GraphQL API!'


# @app.route('/favicon.ico')
# def favicon():
#     return '', 204


# app.add_url_rule(
#     "/graphql",
#     view_func=GraphQLView.as_view(
#         "graphql", schema=Schema(query=Query), graphiql=True
#     ),
# )

# if __name__ == "__main__":
#     app.run(debug=True)


import os
import json
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from strawberry.asgi import GraphQL
import strawberry


def traverse_and_consolidate(leaf_folder):
    consolidated_data = {}

    # Traverse from leaf folder to root
    current_folder = os.path.abspath(leaf_folder)
    while current_folder:
        input_file = os.path.join(current_folder, "input.json")
        if os.path.exists(input_file):
            with open(input_file, "r") as file:
                current_data = json.load(file)
                # Merge current data into the consolidated data
                consolidated_data = merge_data(consolidated_data, current_data)

        # Move to the parent directory
        parent_folder = os.path.dirname(current_folder)
        if current_folder == parent_folder:  # Root folder reached
            break
        current_folder = parent_folder

    # Save the consolidated data as output.json in the leaf folder
    output_file = os.path.join(leaf_folder, "output.json")
    with open(output_file, "w") as file:
        json.dump(consolidated_data, file, indent=4)
    # return consolidated_data, output_file    
    return output_file  # Return the file path instead of the data


def merge_data(child_data, parent_data):
    """
    Merge parent_data into child_data, adding any missing fields from parent_data.
    """
    if not child_data:
        return parent_data

    merged_data = {}
    for key, value in parent_data.items():
        if key in child_data:
            # If both are lists, merge lists by ID
            if isinstance(value, list) and isinstance(child_data[key], list):
                merged_data[key] = merge_records(child_data[key], value)
            # If both are dictionaries, merge dictionaries recursively
            elif isinstance(value, dict) and isinstance(child_data[key], dict):
                merged_data[key] = merge_data(child_data[key], value)
            # Use child data for non-list, non-dict values
            else:
                merged_data[key] = child_data[key]
        else:
            # Add missing keys from parent data
            merged_data[key] = value

    # Include remaining keys from child data
    for key, value in child_data.items():
        if key not in merged_data:
            merged_data[key] = value

    return merged_data


def merge_records(child_records, parent_records):
    """
    Merge lists of records (e.g., "records") by matching on 'id'.
    """
    merged_records = []
    parent_dict = {record.get("id"): record for record in parent_records}

    for child_record in child_records:
        # Merge child record with parent record of the same ID
        merged_record = parent_dict.get(child_record.get("id"), {}).copy()
        merged_record.update(child_record)
        merged_records.append(merged_record)

    # Add records from parent that are missing in child
    child_ids = {record.get("id") for record in child_records}
    for parent_record in parent_records:
        if parent_record.get("id") not in child_ids:
            merged_records.append(parent_record)

    return merged_records

# GraphQL Query Implementation
@strawberry.type
class Query:
    @strawberry.field
    def consolidate(self, leaf_folder: str) -> str:
        try:
            # consolidated_data, output_file = traverse_and_consolidate(leaf_folder)
            # return json.dumps({"message": f"Successfully downloaded at (path: {output_file})","data": consolidated_data,},indent=4,)
            output_file = traverse_and_consolidate(leaf_folder)
            return f"Successfully downloaded at (path: {output_file})"
        except Exception as e:
            return str(e)


schema = strawberry.Schema(Query)
print(strawberry.Schema(Query)) # to print the schema

# FastAPI App
app = FastAPI()

# Add CORS Middleware (optional, for development/testing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this for production to restrict origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GraphQL Route
graphql_app = GraphQL(schema)
app.add_route("/graphql", graphql_app)

# Root Route
@app.get("/", response_class=PlainTextResponse)
def home():
    return "Welcome to the FastAPI GraphQL API!"

# Favicon Route (to prevent browser errors)
@app.get("/favicon.ico", response_class=PlainTextResponse)
def favicon():
    return "", 204


