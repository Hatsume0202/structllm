/**
 * StructLLM Demo - Schema Validator & Output Fixer
 * Pure JS validation against JSON Schema, plus automatic fixing of common LLM output issues.
 */

const SchemaValidator = {
  /**
   * Validate data against a JSON Schema.
   * @param {*} data - The data to validate
   * @param {object} schema - JSON Schema object
   * @returns {{valid: boolean, errors: Array<{path: string, message: string}>}}
   */
  validate(data, schema) {
    const errors = [];

    function validateValue(value, sch, path) {
      if (!sch || typeof sch !== 'object') return;

      if (sch.type === 'object') {
        if (typeof value !== 'object' || value === null || Array.isArray(value)) {
          errors.push({ path: path || 'root', message: `Expected object, got ${typeof value}` });
          return;
        }
        const required = sch.required || [];
        for (const req of required) {
          if (!(req in value)) {
            errors.push({ path: path ? `${path}.${req}` : req, message: `Missing required field '${req}'` });
          }
        }
        for (const [key, propSch] of Object.entries(sch.properties || {})) {
          if (key in value) {
            validateValue(value[key], propSch, path ? `${path}.${key}` : key);
          }
        }
        // Check for additional properties if specified
        if (sch.additionalProperties === false && sch.properties) {
          for (const key of Object.keys(value)) {
            if (!(key in sch.properties)) {
              errors.push({ path: path ? `${path}.${key}` : key, message: `Unexpected field '${key}'` });
            }
          }
        }
      } else if (sch.type === 'array') {
        if (!Array.isArray(value)) {
          errors.push({ path: path || 'root', message: 'Expected array' });
          return;
        }
        if (sch.items) {
          value.forEach((item, i) => validateValue(item, sch.items, `${path}[${i}]`));
        }
        if (sch.minItems !== undefined && value.length < sch.minItems) {
          errors.push({ path, message: `Array must have at least ${sch.minItems} item(s)` });
        }
        if (sch.maxItems !== undefined && value.length > sch.maxItems) {
          errors.push({ path, message: `Array must have at most ${sch.maxItems} item(s)` });
        }
      } else if (sch.type === 'string') {
        if (typeof value !== 'string') {
          errors.push({ path, message: `Expected string, got ${typeof value}` });
        } else {
          if (sch.enum && !sch.enum.includes(value)) {
            errors.push({ path, message: `Value must be one of: ${sch.enum.join(', ')}` });
          }
          if (sch.minLength !== undefined && value.length < sch.minLength) {
            errors.push({ path, message: `Minimum length is ${sch.minLength}` });
          }
          if (sch.maxLength !== undefined && value.length > sch.maxLength) {
            errors.push({ path, message: `Maximum length is ${sch.maxLength}` });
          }
          if (sch.pattern && !new RegExp(sch.pattern).test(value)) {
            errors.push({ path, message: `Value must match pattern: ${sch.pattern}` });
          }
        }
      } else if (sch.type === 'integer') {
        if (typeof value !== 'number' || !Number.isInteger(value)) {
          errors.push({ path, message: `Expected integer, got ${typeof value}${typeof value === 'number' ? ' (not integer)' : ''}` });
        } else {
          if (sch.minimum !== undefined && value < sch.minimum) errors.push({ path, message: `Minimum value is ${sch.minimum}` });
          if (sch.maximum !== undefined && value > sch.maximum) errors.push({ path, message: `Maximum value is ${sch.maximum}` });
        }
      } else if (sch.type === 'number') {
        if (typeof value !== 'number') {
          errors.push({ path, message: `Expected number, got ${typeof value}` });
        } else {
          if (sch.minimum !== undefined && value < sch.minimum) errors.push({ path, message: `Minimum value is ${sch.minimum}` });
          if (sch.maximum !== undefined && value > sch.maximum) errors.push({ path, message: `Maximum value is ${sch.maximum}` });
        }
      } else if (sch.type === 'boolean') {
        if (typeof value !== 'boolean') {
          errors.push({ path, message: `Expected boolean, got ${typeof value}` });
        }
      } else if (sch.type === 'null') {
        if (value !== null) {
          errors.push({ path, message: `Expected null, got ${typeof value}` });
        }
      }
    }

    try {
      validateValue(data, schema, '');
    } catch (e) {
      errors.push({ path: 'root', message: `Validation error: ${e.message}` });
    }

    return {
      valid: errors.length === 0,
      errors
    };
  },

  /**
   * Attempt to fix common JSON issues in LLM output.
   * @param {string} rawText - Raw LLM output text
   * @returns {{success: boolean, data?: object, text?: string, fixes?: string[], error?: string}}
   */
  fixOutput(rawText) {
    let text = rawText.trim();
    const fixes = [];

    if (!text) {
      return { success: false, error: 'Empty input' };
    }

    // Remove markdown code blocks (including with language specifiers)
    const codeBlockMatch = text.match(/```(?:json)?\s*\n?([\s\S]*?)\n?```/);
    if (codeBlockMatch) {
      text = codeBlockMatch[1].trim();
      fixes.push('Removed markdown code block markers');
    }

    // Remove comments (both // and /* */)
    const hadComments = text.includes('//') || text.includes('/*');
    text = text.replace(/\/\/[^\n]*/g, '');
    text = text.replace(/\/\*[\s\S]*?\*\//g, '');
    if (hadComments) {
      fixes.push('Removed comments');
    }

    // Fix single quotes to double quotes (with awareness of strings)
    if (text.includes("'")) {
      let result = '';
      let inDouble = false;
      let inSingle = false;
      let escape = false;
      for (const ch of text) {
        if (escape) { result += ch; escape = false; continue; }
        if (ch === '\\') { result += ch; escape = true; continue; }
        if (ch === '"' && !inSingle) { inDouble = !inDouble; result += ch; continue; }
        if (ch === "'" && !inDouble) { inSingle = !inSingle; result += '"'; continue; }
        result += ch;
      }
      text = result;
      fixes.push('Converted single quotes to double quotes');
    }

    // Fix trailing commas in objects and arrays
    text = text.replace(/,\s*([}\]])/g, '$1');
    if (/,?\s*[}\]]/.test(text)) {
      fixes.push('Removed trailing commas');
    }

    // Fix unquoted keys (must be followed by colon)
    text = text.replace(/([{,]\s*)(\w[\w\d_]*)(?=\s*:)/g, '$1"$2"');

    // Fix Python boolean/null values
    const hadPythonBools = /:\s*True\b/.test(text) || /:\s*False\b/.test(text) || /:\s*None\b/.test(text);
    text = text.replace(/:\s*True\b/g, ': true');
    text = text.replace(/:\s*False\b/g, ': false');
    text = text.replace(/:\s*None\b/g, ': null');
    if (hadPythonBools) {
      fixes.push('Fixed Python-style boolean/null values');
    }

    // Try parsing
    try {
      const data = JSON.parse(text);
      return { success: true, data, text, fixes };
    } catch (e) {
      // Try adding missing closing bracket/brace
      const trimmed = text.trim();
      if (trimmed.startsWith('{') && !trimmed.endsWith('}')) {
        text = trimmed + '}';
        fixes.push('Added missing closing brace');
      } else if (trimmed.startsWith('[') && !trimmed.endsWith(']')) {
        text = trimmed + ']';
        fixes.push('Added missing closing bracket');
      }

      try {
        const data = JSON.parse(text);
        return { success: true, data, text, fixes };
      } catch (e2) {
        return { success: false, error: e2.message, fixes };
      }
    }
  },

  /**
   * Get human-readable fix suggestions for raw LLM output.
   * @param {string} rawText - Raw LLM output text
   * @param {object} schema - JSON Schema object
   * @returns {string[]} Array of suggestion strings
   */
  getSuggestions(rawText, schema) {
    const suggestions = [];
    const parsed = this._tryParse(rawText);

    if (!parsed) {
      suggestions.push('The output is not valid JSON.');
      if (rawText.includes("'")) suggestions.push('Use double quotes (") instead of single quotes.');
      if (/True|False/.test(rawText)) suggestions.push('Use lowercase true/false instead of Python-style True/False.');
      if (/,\s*[}\]]/.test(rawText)) suggestions.push('Remove trailing commas.');
      if (/[{,]\s*\w+\s*:/.test(rawText)) suggestions.push('Ensure all object keys are enclosed in double quotes.');
      if (rawText.includes('None')) suggestions.push('Replace None with null.');
      return suggestions;
    }

    if (!schema || typeof schema !== 'object') {
      suggestions.push('No valid schema provided for validation.');
      return suggestions;
    }

    const result = this.validate(parsed, schema);
    if (result.valid) {
      suggestions.push('The output is already valid!');
      return suggestions;
    }

    for (const err of result.errors) {
      suggestions.push(`At '${err.path}': ${err.message}`);
    }

    // Add structural suggestions
    if (typeof parsed === 'object' && parsed !== null && schema.properties) {
      const missing = (schema.required || []).filter(r => !(r in parsed));
      if (missing.length > 0) {
        suggestions.push(`Missing required fields: ${missing.join(', ')}. Consider providing default values.`);
      }
      const extra = Object.keys(parsed).filter(k => !(k in (schema.properties || {})));
      if (extra.length > 0 && schema.additionalProperties === false) {
        suggestions.push(`Unexpected fields: ${extra.join(', ')}. Remove or adjust the schema.`);
      }
    }

    return suggestions;
  },

  /**
   * Attempt to parse a string as JSON safely.
   * @private
   */
  _tryParse(text) {
    try { return JSON.parse(text); } catch { return null; }
  }
};

window.SchemaValidator = SchemaValidator;
