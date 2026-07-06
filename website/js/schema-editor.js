/**
 * StructLLM Demo - Schema Editor
 * CodeMirror 5-based JSON Schema editor with validation.
 */

const SchemaEditor = {
  editor: null,
  listeners: [],

  exampleSchema: {
    $schema: 'http://json-schema.org/draft-07/schema#',
    title: 'Product',
    description: 'A product in the online catalog',
    type: 'object',
    properties: {
      id: { type: 'integer', description: 'Unique product identifier' },
      name: { type: 'string', description: 'Product name', minLength: 1, maxLength: 100 },
      price: { type: 'number', description: 'Product price in USD', minimum: 0, exclusiveMinimum: true },
      inStock: { type: 'boolean', description: 'Whether the product is currently in stock' },
      category: {
        type: 'string',
        description: 'Product category',
        enum: ['Electronics', 'Clothing', 'Food', 'Books', 'Home']
      },
      tags: {
        type: 'array',
        description: 'Product tags for search',
        items: { type: 'string' },
        minItems: 1
      },
      releaseDate: {
        type: 'string',
        description: 'Release date',
        format: 'date'
      }
    },
    required: ['id', 'name', 'price', 'category']
  },

  /**
   * Initialize CodeMirror 5 on the schema textarea.
   */
  init() {
    const textarea = document.getElementById('schema-input');
    if (!textarea) {
      console.warn('SchemaEditor: #schema-input not found');
      return;
    }

    // Create CodeMirror editor
    this.editor = CodeMirror.fromTextArea(textarea, {
      mode: { name: 'javascript', json: true },
      lineNumbers: true,
      lineWrapping: true,
      indentUnit: 2,
      tabSize: 2,
      gutters: ['CodeMirror-lint-markers']
    });

    // Wire buttons
    document.getElementById('btn-validate-schema')
      ?.addEventListener('click', () => this.validate());
    document.getElementById('btn-format-schema')
      ?.addEventListener('click', () => this.formatJSON());
    document.getElementById('btn-load-example')
      ?.addEventListener('click', () => this.loadExample());

    // Apply theme
    this.applyTheme();

    // Notify listeners on changes (debounced)
    let changeTimeout = null;
    this.editor.on('change', () => {
      clearTimeout(changeTimeout);
      changeTimeout = setTimeout(() => {
        const schema = this.getSchema();
        if (schema) {
          this._notifyListeners(schema);
        }
      }, 500);
    });

    // Validate initial content
    setTimeout(() => this.validate(), 200);

    // Re-validate when theme changes (CM5 needs refresh)
    if (window.ThemeManager) {
      const origSetTheme = ThemeManager.setTheme;
      ThemeManager.setTheme = function (theme) {
        origSetTheme.call(this, theme);
        SchemaEditor.applyTheme();
      };
    }
  },

  /**
   * Get the current schema as a parsed object or null.
   * @returns {object|null}
   */
  getSchema() {
    if (!this.editor) return null;
    try {
      const val = this.editor.getValue().trim();
      if (!val) return null;
      return JSON.parse(val);
    } catch (e) {
      return null;
    }
  },

  /**
   * Set the editor content from a schema object.
   * @param {object} obj - Schema object
   */
  setSchema(obj) {
    if (!this.editor) return;
    this.editor.setValue(JSON.stringify(obj, null, 2));
  },

  /**
   * Validate the schema in the editor.
   */
  validate() {
    const errorDisplay = document.getElementById('schema-error');
    if (!errorDisplay) return;

    try {
      const val = this.editor.getValue().trim();
      if (!val) {
        errorDisplay.textContent = 'Please enter a JSON Schema.';
        errorDisplay.className = 'error-msg';
        return;
      }

      const schema = JSON.parse(val);
      const errors = this._validateStructure(schema);

      if (errors.length === 0) {
        errorDisplay.innerHTML = '<strong>Schema is valid</strong> &check;';
        errorDisplay.className = 'success-msg';
        this._notifyListeners(schema);
      } else {
        errorDisplay.textContent = errors.join('\n');
        errorDisplay.className = 'error-msg';
      }
    } catch (e) {
      errorDisplay.textContent = 'Invalid JSON: ' + e.message;
      errorDisplay.className = 'error-msg';
    }
  },

  /**
   * Pretty-print the current JSON.
   */
  formatJSON() {
    if (!this.editor) return;
    try {
      const val = this.editor.getValue().trim();
      if (!val) return;
      const parsed = JSON.parse(val);
      this.editor.setValue(JSON.stringify(parsed, null, 2));
    } catch (e) {
      // User can see the error via Validate
    }
  },

  /**
   * Load the example schema.
   */
  loadExample() {
    this.setSchema(this.exampleSchema);
    const errorDisplay = document.getElementById('schema-error');
    if (errorDisplay) {
      errorDisplay.textContent = '';
      errorDisplay.className = '';
    }
    setTimeout(() => this.validate(), 150);
  },

  /**
   * Apply the current theme to CodeMirror.
   */
  applyTheme() {
    if (!this.editor) return;
    const theme = document.documentElement.getAttribute('data-theme') || 'light';
    this.editor.setOption('theme', theme === 'dark' ? 'material' : 'default');
    setTimeout(() => this.editor.refresh(), 50);
  },

  /**
   * Register a listener for schema changes.
   * @param {function} fn - Callback with (schema)
   * @returns {function} unsubscribe
   */
  onChange(fn) {
    this.listeners.push(fn);
    return () => {
      const idx = this.listeners.indexOf(fn);
      if (idx >= 0) this.listeners.splice(idx, 1);
    };
  },

  // ---- Private ----

  _notifyListeners(schema) {
    for (const fn of this.listeners) {
      try { fn(schema); } catch (e) { /* swallow */ }
    }
  },

  /**
   * Validate the structural integrity of a JSON Schema.
   * @param {object} schema
   * @returns {string[]} Array of error/warning messages
   */
  _validateStructure(schema) {
    const errors = [];

    if (!schema || typeof schema !== 'object' || Array.isArray(schema)) {
      errors.push('Schema must be a JSON object.');
      return errors;
    }

    if (!schema.type) {
      errors.push('Warning: Schema should have a "type" field (commonly "object").');
    }

    if (schema.type === 'object') {
      if (schema.properties !== undefined) {
        if (typeof schema.properties !== 'object' || Array.isArray(schema.properties)) {
          errors.push('"properties" must be an object mapping field names to schemas.');
        }
      }
      if (schema.required !== undefined) {
        if (!Array.isArray(schema.required)) {
          errors.push('"required" must be an array of strings.');
        } else {
          for (const r of schema.required) {
            if (typeof r !== 'string') {
              errors.push('"required" array must contain only strings.');
              break;
            }
          }
          if (schema.properties && typeof schema.properties === 'object') {
            for (const r of schema.required) {
              if (!(r in schema.properties)) {
                errors.push('Warning: Required field "' + r + '" is not defined in "properties".');
              }
            }
          }
        }
      }
    }

    if (schema.type === 'array' && schema.items !== undefined) {
      if (typeof schema.items !== 'object') {
        errors.push('"items" must be a schema object or array of schemas.');
      }
    }

    if (schema.enum !== undefined && !Array.isArray(schema.enum)) {
      errors.push('"enum" must be an array.');
    }

    return errors;
  }
};

window.SchemaEditor = SchemaEditor;
