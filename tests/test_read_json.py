import json

# Read the JSON file
with open('demo/cards_details.json', 'r') as file:
    data = json.load(file)

# Now `data` is a list of dictionaries
print(data)
print(data[0]['name'])  # Access the name of the first item
