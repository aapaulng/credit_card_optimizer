import yaml
import numpy as np

with open('demo/config.yaml') as f:
    config = yaml.safe_load(f)

print(config['categories_that_cant_go_others'])
print(config['categories_that_can_stack'])

test = np.array([j for i,j in config['categories_that_can_stack'].items()])
print(test.flatten())