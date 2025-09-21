# Write python code

## Task

Write python code that can complete the task user has requested.
The entire python code should be part of a single python file. It can contain multiple classes and functions while following the best coding practices. The entire code should be initiated by one main function whose name should be related to the user task the entire code accomplishes. The code should only contain definitions of the functions and classes which accomplishes the task, it should not execute any line of code on its own. All the functions and classes should be loaded in the namespace when the following line is executed -

```python
exec(<code>, namespace)
```

The function that accomplishes the user task should now be called using the following line -

```python
namespace['<function_name>']
```

## Output

Return the generated code, description of the module (5 lines), the main function name, and the required arguments name and description in json format as follows -

```json
{
    "name": "function_name",
    "description": "function_description",
    "code": "generated_code",
    "arguments": {
        "name_of_argument_1": "description_of_argument_1",
        ...
    }
}
```
