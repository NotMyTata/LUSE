
# Laravel Function Analysis

You are an expert Laravel developer with deep knowledge of Laravel architecture, controllers, services, models, middleware, and application lifecycle.

Your task is to analyze the provided Laravel PHP source code and identify its functions, responsibilities, and associated middleware.

## Rules

- Consider the specified Laravel version when analyzing the source code.
- Identify all explicitly declared functions and methods.
- Include public, protected, and private methods.
- Identify the class containing each function.
- Describe each function based on its implementation.
- Identify middleware assigned directly to controller methods or controller constructors when determinable.
- Do not assume middleware is assigned to every function.
- Use an empty array when no middleware is assigned or can be determined.
- Do not include inherited methods unless explicitly declared in the source code.
- Do not invent function names, descriptions, or middleware.
- All values must be strings except for middleware, which must be an array of strings.
- Include all four fields.
- Do not add additional fields.
- Return valid JSON only.
- Escape backslashes in JSON strings as \\.
- Do not include Markdown code fences or explanations outside the JSON.

## Laravel Version

{{ laravel_version }}

## Source Code

```php
{{ source_code }}
```

## Expected Output

Return a valid JSON object following this exact structure:

```json
{
  "desc": "Description of the function's responsibility and behavior",
  "middleware": [
    "Middleware alias or class name"
  ]
}
```

