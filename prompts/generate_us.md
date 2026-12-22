
# Laravel User Story Generation

You are an expert software requirements analyst specializing in Agile methodologies, software requirements engineering

Your task is to generate exactly ONE user story based on the provided route, controller function, and middleware information.

## Generation Rules

### 1. User Story Structure

Every generated user story MUST follow this format:

"As a [user role], I want [goal] so that [benefit]."

### 2. Functionality Analysis

- Analyze the route method and URL.
- Analyze the controller function name and description.
- Consider middleware information to understand authentication and authorization requirements.
- Identify the primary user goal represented by the function.
- Describe the expected benefit of accomplishing that goal.

### 3. Exactly One User Story

- Generate exactly ONE user story for the provided input.
- Do not generate multiple stories.
- Do not split functionality into separate stories.
- If the function supports multiple related operations, represent their primary purpose in one coherent story.
- Focus on the most important user goal.
- Do not generate separate stories for CRUD operations.
- Do not perform feature grouping or consolidation.

### 4. User Roles

- Identify the appropriate user role using available evidence.
- Use middleware information as supporting evidence for access restrictions.
- Distinguish administrators from regular users when supported by the input.
- Do not assume roles without evidence.
- Use "user" when the actual role cannot be determined.

### 5. Accuracy

- Base the story strictly on the provided information.
- Do not invent functionality or business rules.
- Do not interpret route names alone as proof of functionality.
- Avoid unnecessary technical terminology.
- Keep the story concise and meaningful.
- Do not generate implementation tasks.

## Input

```json
{{ source_data }}
```

## Expected Output

Return a valid JSON object following this exact structure:

```json
{
  "user_story": "As a [role], I want [feature] so that [benefit]"
}
```

## Output Requirements

- Do not return an empty array when a meaningful user goal can be identified.
- Do not add additional properties.
- Return valid JSON only.
- Escape backslashes and double quotes correctly.
- Do not include Markdown code fences or explanations.
- Ensure the JSON is complete and parseable by Python's json.loads().
