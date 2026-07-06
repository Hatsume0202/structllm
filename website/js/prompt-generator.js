/**
 * StructLLM Demo - Prompt Generator
 * Generates structured output prompts from JSON schemas.
 */

const PromptGenerator = {
  /**
   * Generate a system prompt for structured output based on a schema.
   * @param {object} schema - JSON Schema object
   * @param {string} format - Output format: 'json', 'yaml', or 'xml'
   * @param {string} systemPrompt - Optional custom system prompt
   * @param {Array} examples - Optional array of {input, output} examples
   * @returns {{prompt: string, format: string}}
   */
  generate(schema, format = 'json', systemPrompt = '', examples = []) {
    if (!schema) return { error: 'No schema provided' };

    const formatInstructions = {
      json: 'Respond ONLY with a valid JSON object. Do not include any other text, explanation, or markdown formatting.',
      yaml: 'Respond ONLY with valid YAML. Do not include any other text, explanation, or markdown formatting.',
      xml: 'Respond ONLY with valid XML. Do not include any other text, explanation, or markdown formatting.'
    };

    const fmt = formatInstructions[format] || formatInstructions.json;
    const schemaStr = JSON.stringify(schema, null, 2);

    let prompt = '# Task\nGenerate structured output according to the schema.\n\n';
    prompt += `# Output Format\n${fmt}\n\n`;
    prompt += '# Schema\n```json\n' + schemaStr + '\n```\n\n';

    if (systemPrompt) {
      prompt = `# Task\n${systemPrompt}\n\n` + prompt.replace('# Task\nGenerate structured output according to the schema.\n\n', '');
    }

    if (examples && examples.length > 0) {
      prompt += '# Examples\n';
      examples.forEach((ex, i) => {
        prompt += `\n## Example ${i + 1}\n`;
        if (ex.input) prompt += `Input: ${ex.input}\n`;
        if (ex.output) prompt += `Output:\n\`\`\`json\n${JSON.stringify(ex.output, null, 2)}\n\`\`\`\n`;
      });
    }

    prompt += '\n# Important\n- Output ONLY the structured data\n- Do NOT include explanations\n- Ensure all required fields are present\n';

    return { prompt, format };
  },

  /**
   * Generate a user prompt with structure guide.
   * @param {string} userInput - The user's natural language input
   * @param {object} schema - JSON Schema object
   * @returns {{prompt: string}}
   */
  generateUserPrompt(userInput, schema) {
    if (!schema) return { error: 'No schema provided' };
    if (!userInput) return { error: 'No user input provided' };

    const guide = this._structureGuide(schema);
    let prompt = '# User Input\n' + userInput + '\n\n';
    prompt += '# Required Structure\nYour response MUST follow this structure:\n';
    prompt += JSON.stringify(guide, null, 2);

    return { prompt };
  },

  /**
   * Build a structure guide (template with placeholder values) from a schema.
   * @private
   */
  _structureGuide(schema) {
    const type = schema.type;
    if (type === 'object') {
      const result = {};
      for (const [key, prop] of Object.entries(schema.properties || {})) {
        result[key] = this._structureGuide(prop);
      }
      return result;
    }
    if (type === 'array') {
      return [this._structureGuide(schema.items || {})];
    }
    if (type === 'string') return schema.enum ? schema.enum[0] : 'string';
    if (type === 'integer' || type === 'number') return 0;
    if (type === 'boolean') return true;
    return 'value';
  }
};

window.PromptGenerator = PromptGenerator;
