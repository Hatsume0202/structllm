/**
 * StructLLM Demo - Main Application
 * Orchestrates tab navigation, cross-component communication, and workflow.
 */

const App = {
  currentTab: 'schema-editor',

  /**
   * Initialize the application.
   */
  init() {
    ThemeManager.init();
    SchemaEditor.init();
    this.initTabs();
    this.wireComponents();
    this.initHashRouting();
  },

  /**
   * Set up tab click handlers and hash routing fallback.
   */
  initTabs() {
    document.querySelectorAll('.tab-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        const tab = this.getAttribute('data-tab');
        App.switchTab(tab);
        // Update hash without triggering hashchange
        if (window.location.hash !== '#' + tab) {
          history.pushState(null, '', '#' + tab);
        }
      });
    });
  },

  /**
   * Switch to a tab by name.
   * @param {string} tab - Tab identifier
   */
  switchTab(tab) {
    this.currentTab = tab;

    // Update button states
    document.querySelectorAll('.tab-btn').forEach(function (b) {
      const isActive = b.getAttribute('data-tab') === tab;
      b.classList.toggle('active', isActive);
      b.setAttribute('aria-selected', isActive ? 'true' : 'false');
    });

    // Update panel visibility
    document.querySelectorAll('.tab-panel').forEach(function (p) {
      const isActive = p.id === tab + '-panel';
      p.classList.toggle('active', isActive);
    });

    // Refresh schema editor when showing that tab
    if (tab === 'schema-editor' && SchemaEditor.editor) {
      setTimeout(function () { SchemaEditor.editor.refresh(); }, 100);
    }
  },

  /**
   * Initialize hash-based routing.
   */
  initHashRouting() {
    function routeFromHash() {
      const hash = window.location.hash.replace('#', '');
      const validTabs = ['schema-editor', 'prompt-generator', 'validator', 'interactive-demo'];
      if (validTabs.indexOf(hash) !== -1) {
        App.switchTab(hash);
      }
    }

    window.addEventListener('hashchange', routeFromHash);

    // Route on initial load
    if (window.location.hash) {
      routeFromHash();
    }
  },

  /**
   * Wire up all interactive components.
   */
  wireComponents() {
    // Schema changes update all dependent components
    SchemaEditor.onChange(function () {
      // Re-generate prompt if on that tab
      if (App.currentTab === 'prompt-generator') {
        App._updateCharCount();
      }
    });

    // Prompt generator
    document.getElementById('btn-generate-prompt')
      ?.addEventListener('click', function () { App.generatePrompt(); });
    document.getElementById('btn-copy-prompt')
      ?.addEventListener('click', function (e) { App.copyToClipboard('generated-prompt', e); });
    document.getElementById('output-format')
      ?.addEventListener('change', function () { App._updateCharCount(); });
    document.getElementById('system-prompt-input')
      ?.addEventListener('input', function () { App._updateCharCount(); });

    // Validator & Fixer
    document.getElementById('btn-validate-output')
      ?.addEventListener('click', function () { App.validateOutput(); });
    document.getElementById('btn-auto-fix')
      ?.addEventListener('click', function () { App.fixOutput(); });
    document.getElementById('btn-get-suggestions')
      ?.addEventListener('click', function () { App.getSuggestions(); });
    document.getElementById('btn-copy-fixed')
      ?.addEventListener('click', function (e) { App.copyToClipboard('fixed-output', e); });

    // Interactive Demo
    document.getElementById('btn-run-demo')
      ?.addEventListener('click', function () { App.runInteractiveDemo(); });
  },

  // ==================== Prompt Generator ====================

  /**
   * Generate a prompt from the schema and display it.
   */
  generatePrompt() {
    const schema = SchemaEditor.getSchema();
    if (!schema) {
      this._showAlert('prompt-result', 'error', 'Invalid schema. Please check the Schema Editor tab first.');
      return;
    }

    const format = document.getElementById('output-format')?.value || 'json';
    const systemPrompt = document.getElementById('system-prompt-input')?.value || '';
    const examplesText = document.getElementById('few-shot-examples')?.value || '';
    let examples = [];

    // Parse examples
    if (examplesText.trim()) {
      try {
        const parsed = JSON.parse(examplesText.trim());
        examples = Array.isArray(parsed) ? parsed : [parsed];
      } catch (e) {
        this._showAlert('prompt-result', 'warning', 'Could not parse examples. They will be ignored. Error: ' + e.message);
      }
    }

    const result = PromptGenerator.generate(schema, format, systemPrompt, examples);
    if (result.error) {
      this._showAlert('prompt-result', 'error', result.error);
      return;
    }

    // Display the generated prompt
    const wrapper = document.getElementById('generated-prompt-wrapper');
    const promptDisplay = document.getElementById('generated-prompt');
    if (wrapper && promptDisplay) {
      wrapper.style.display = 'block';
      promptDisplay.textContent = result.prompt;
    }

    this._showAlert('prompt-result', 'success',
      'Prompt generated successfully (' + result.prompt.length + ' characters, ' + format.toUpperCase() + ' format).'
    );

    this._updateCharCount();
  },

  /**
   * Update the character count display.
   */
  _updateCharCount() {
    const promptDisplay = document.getElementById('generated-prompt');
    const countDisplay = document.getElementById('char-count');
    if (promptDisplay && countDisplay) {
      const len = promptDisplay.textContent ? promptDisplay.textContent.length : 0;
      countDisplay.textContent = len + ' characters';
    }
  },

  // ==================== Validator & Fixer ====================

  /**
   * Validate LLM output against the current schema.
   */
  validateOutput() {
    const schema = SchemaEditor.getSchema();
    const output = document.getElementById('llm-output')?.value;

    if (!schema) {
      this._showAlert('validation-errors', 'error', 'Invalid schema. Please check the Schema Editor tab first.');
      return;
    }
    if (!output || !output.trim()) {
      this._showAlert('validation-errors', 'error', 'Please paste LLM output to validate.');
      return;
    }

    let data;
    try {
      data = JSON.parse(output.trim());
    } catch (e) {
      this._showAlert('validation-errors', 'warning',
        'Output is not valid JSON. Try the Auto-Fix button first. Error: ' + e.message
      );
      this._updateErrorBadge(0);
      document.getElementById('fixed-output-wrapper').style.display = 'none';
      return;
    }

    const result = SchemaValidator.validate(data, schema);
    const errorsDiv = document.getElementById('validation-errors');

    if (result.valid) {
      errorsDiv.innerHTML = '<div class="alert alert-success">Output is valid. All fields match the schema.</div>';
    } else {
      let html = '<div class="alert alert-error">Found ' + result.errors.length + ' validation error(s):</div>';
      html += '<ul class="error-list">';
      result.errors.forEach(function (err) {
        html += '<li><span class="error-severity error">Error</span> <span class="error-path">' +
                App._escapeHtml(err.path || 'root') + '</span> <span class="error-msg-text">' +
                App._escapeHtml(err.message) + '</span></li>';
      });
      html += '</ul>';
      errorsDiv.innerHTML = html;
    }

    this._updateErrorBadge(result.errors.length);
    document.getElementById('fixed-output-wrapper').style.display = 'none';
  },

  /**
   * Auto-fix malformed LLM output.
   */
  fixOutput() {
    const schema = SchemaEditor.getSchema();
    const output = document.getElementById('llm-output')?.value;

    if (!schema) {
      this._showAlert('validation-errors', 'error', 'Invalid schema. Please check the Schema Editor tab first.');
      return;
    }
    if (!output || !output.trim()) {
      this._showAlert('validation-errors', 'error', 'Please paste malformed LLM output to fix.');
      return;
    }

    const result = SchemaValidator.fixOutput(output.trim());
    const errorsDiv = document.getElementById('validation-errors');

    if (result.success) {
      let html = '<div class="alert alert-success">Output fixed successfully!</div>';
      if (result.fixes.length > 0) {
        html += '<div class="fix-details"><strong>Fixes applied:</strong><ul>';
        result.fixes.forEach(function (f) {
          html += '<li>' + App._escapeHtml(f) + '</li>';
        });
        html += '</ul></div>';
      }

      errorsDiv.innerHTML = html;

      // Show fixed output
      const wrapper = document.getElementById('fixed-output-wrapper');
      const fixedDisplay = document.getElementById('fixed-output');
      if (wrapper && fixedDisplay) {
        wrapper.style.display = 'block';
        fixedDisplay.textContent = JSON.stringify(result.data, null, 2);
      }

      // Also validate the fixed output
      if (result.data) {
        const validation = SchemaValidator.validate(result.data, schema);
        this._updateErrorBadge(validation.errors.length);

        if (!validation.valid) {
          let vhtml = '<div class="alert alert-warning mt-16">Fixed output still has ' + validation.errors.length + ' schema issue(s):</div>';
          vhtml += '<ul class="error-list">';
          validation.errors.forEach(function (err) {
            vhtml += '<li><span class="error-severity warning">Warning</span> <span class="error-path">' +
                     App._escapeHtml(err.path || 'root') + '</span> <span class="error-msg-text">' +
                     App._escapeHtml(err.message) + '</span></li>';
          });
          vhtml += '</ul>';
          // Append under the fix details
          errorsDiv.innerHTML += vhtml;
        }
      }
    } else {
      errorsDiv.innerHTML = '<div class="alert alert-error">Could not fix output: ' +
                            this._escapeHtml(result.error) + '</div>';
      if (result.fixes && result.fixes.length > 0) {
        let fhtml = '<div class="fix-details"><strong>Partial fixes applied:</strong><ul>';
        result.fixes.forEach(function (f) {
          fhtml += '<li>' + App._escapeHtml(f) + '</li>';
        });
        fhtml += '</ul></div>';
        errorsDiv.innerHTML += fhtml;
      }
      document.getElementById('fixed-output-wrapper').style.display = 'none';
    }
  },

  /**
   * Get fix suggestions for LLM output.
   */
  getSuggestions() {
    const schema = SchemaEditor.getSchema();
    const output = document.getElementById('llm-output')?.value;

    if (!schema) {
      this._showAlert('fix-suggestions', 'error', 'Invalid schema.');
      return;
    }
    if (!output || !output.trim()) {
      this._showAlert('fix-suggestions', 'error', 'Please paste LLM output for analysis.');
      return;
    }

    const suggestions = SchemaValidator.getSuggestions(output.trim(), schema);
    const suggDiv = document.getElementById('fix-suggestions');

    let html = '<div class="alert alert-info">Analysis complete &mdash; ' + suggestions.length + ' suggestions:</div>';
    html += '<ul class="error-list">';
    if (suggestions.length === 0) {
      html += '<li class="success-msg" style="border-left-color:var(--success);">No issues found. The output looks good!</li>';
    } else {
      suggestions.forEach(function (s) {
        html += '<li><span class="error-msg-text">' + App._escapeHtml(s) + '</span></li>';
      });
    }
    html += '</ul>';
    suggDiv.innerHTML = html;
  },

  /**
   * Update the error count badge.
   * @param {number} count
   */
  _updateErrorBadge(count) {
    const badge = document.getElementById('error-count-badge');
    if (!badge) return;
    if (count > 0) {
      badge.style.display = 'inline-flex';
      badge.textContent = count + ' error' + (count !== 1 ? 's' : '');
      badge.className = 'badge ' + (count > 0 ? 'badge-danger' : 'badge-success');
    } else {
      badge.style.display = 'none';
    }
  },

  // ==================== Interactive Demo ====================

  /**
   * Run the complete interactive demo workflow.
   */
  runInteractiveDemo() {
    const schema = SchemaEditor.getSchema();
    if (!schema) {
      this._showAlert('demo-result', 'error',
        'No valid schema found. Please go to the Schema Editor tab and create or load a schema first.'
      );
      return;
    }

    const resultDiv = document.getElementById('demo-result');
    if (!resultDiv) return;

    var html = '<div class="workflow-steps-container">';
    var allSuccess = true;

    // Step 1: Schema
    html += '<div class="workflow-step-item completed">';
    html += '  <span class="step-badge">1</span>';
    html += '  <div class="step-title">Schema Loaded</div>';
    html += '  <div class="step-content">Schema: <strong>' + this._escapeHtml(schema.title || schema.$id || 'Untitled') + '</strong>';
    if (schema.description) html += ' &mdash; ' + this._escapeHtml(schema.description);
    html += '</div></div>';

    // Step 2: Generate Prompt
    html += '<div class="workflow-step-item completed">';
    html += '  <span class="step-badge">2</span>';
    html += '  <div class="step-title">Prompt Generated</div>';
    html += '  <div class="step-content">';
    var promptResult = PromptGenerator.generate(schema, 'json', '');
    if (promptResult && !promptResult.error) {
      allSuccess = true;
      html += 'Prompt length: ' + promptResult.prompt.length + ' characters.';
      html += ' <button class="btn btn-sm btn-secondary" onclick="App._viewPromptFromWorkflow()">View Prompt</button>';
      App._lastWorkflowPrompt = promptResult.prompt;
    } else {
      allSuccess = false;
      html += '<span class="error-msg">Failed to generate prompt.</span>';
    }
    html += '</div></div>';

    // Step 3: Generate Mock Output
    html += '<div class="workflow-step-item completed">';
    html += '  <span class="step-badge">3</span>';
    html += '  <div class="step-title">Mock Output Generated</div>';
    html += '  <div class="step-content">';
    var mockData = App._generateMockData(schema);
    if (mockData !== null) {
      var mockJson = JSON.stringify(mockData, null, 2);
      App._mockOutput = mockJson;
      html += 'Generated sample data from schema. <button class="btn btn-sm btn-secondary" onclick="alert(App._mockOutput)">Preview</button>';
    } else {
      allSuccess = false;
      html += '<span class="error-msg">Could not generate mock data.</span>';
    }
    html += '</div></div>';

    // Step 4: Validate Mock Output
    html += '<div class="workflow-step-item completed">';
    html += '  <span class="step-badge">4</span>';
    html += '  <div class="step-title">Validation</div>';
    html += '  <div class="step-content">';
    if (mockData !== null) {
      var validation = SchemaValidator.validate(mockData, schema);
      if (validation.valid) {
        html += 'Mock data passes schema validation.';
      } else {
        allSuccess = false;
        html += 'Found ' + validation.errors.length + ' issue(s) in mock data.';
      }
    } else {
      html += 'Skipped — no mock data.';
      allSuccess = false;
    }
    html += '</div></div>';

    // Step 5: Auto-Fix (demonstrate with intentionally broken output)
    html += '<div class="workflow-step-item completed">';
    html += '  <span class="step-badge">5</span>';
    html += '  <div class="step-title">Auto-Fix Demonstration</div>';
    html += '  <div class="step-content">';

    // Create intentionally broken JSON to demonstrate fixing
    var brokenJson = App._createBrokenOutput(schema);
    if (brokenJson !== null) {
      var fixResult = SchemaValidator.fixOutput(brokenJson);
      if (fixResult.success) {
        html += 'Simulated malformed JSON was fixed. Applied ' + fixResult.fixes.length + ' fix(es):';
        if (fixResult.fixes.length > 0) {
          html += '<ul style="margin:4px 0 0 20px;font-size:0.85rem;">';
          fixResult.fixes.forEach(function (f) {
            html += '<li>' + App._escapeHtml(f) + '</li>';
          });
          html += '</ul>';
        }
        // Store fixed data for display
        App._demoFixedData = fixResult.data;
      } else {
        html += '<span class="error-msg">Fix failed: ' + App._escapeHtml(fixResult.error) + '</span>';
        allSuccess = false;
      }
    }
    html += '</div></div>';

    html += '</div>'; // .workflow-steps-container

    // Show final output
    if (App._demoFixedData) {
      html += '<div class="card mt-16">';
      html += '  <div class="card-header"><h3>Final Validated Output</h3></div>';
      html += '  <div class="card-body">';
      html += '    <div class="code-area" style="max-height:400px;">' + App._escapeHtml(JSON.stringify(App._demoFixedData, null, 2)) + '</div>';
      html += '  </div>';
      html += '  <div class="card-footer">';
      html += '    <button class="btn btn-sm btn-secondary" onclick="document.getElementById(\'llm-output\').value = JSON.stringify(App._demoFixedData, null, 2); App.switchTab(\'validator\')">Send to Validator</button>';
      html += '  </div>';
      html += '</div>';
    }

    // Summary
    var summaryClass = allSuccess ? 'success-msg' : 'warning-msg';
    html += '<div class="' + summaryClass + ' mt-16">';
    html += allSuccess
      ? 'Demo completed successfully. The full pipeline works end-to-end.'
      : 'Demo completed with some issues. Review the steps above.';
    html += '</div>';

    resultDiv.innerHTML = html;
  },

  /**
   * View the prompt generated during the workflow.
   * @private
   */
  _viewPromptFromWorkflow() {
    if (App._lastWorkflowPrompt) {
      App.switchTab('prompt-generator');
      var wrapper = document.getElementById('generated-prompt-wrapper');
      var promptDisplay = document.getElementById('generated-prompt');
      if (wrapper && promptDisplay) {
        wrapper.style.display = 'block';
        promptDisplay.textContent = App._lastWorkflowPrompt;
      }
      App._updateCharCount();
    }
  },

  /**
   * Generate mock data from a schema.
   * @param {object} schema
   * @returns {*}
   * @private
   */
  _generateMockData(schema) {
    if (!schema || typeof schema !== 'object') return null;

    if (schema.type === 'object' || !schema.type) {
      var obj = {};
      var props = schema.properties || {};
      for (var key in props) {
        if (props.hasOwnProperty(key)) {
          obj[key] = App._generateMockValue(props[key]);
        }
      }
      // Ensure required fields
      if (schema.required && Array.isArray(schema.required)) {
        for (var i = 0; i < schema.required.length; i++) {
          var req = schema.required[i];
          if (!(req in obj) && props[req]) {
            obj[req] = App._generateMockValue(props[req]);
          }
        }
      }
      return obj;
    }

    return App._generateMockValue(schema);
  },

  /**
   * Generate a mock value for a single schema property.
   * @param {object} propSchema
   * @returns {*}
   * @private
   */
  _generateMockValue(propSchema) {
    if (!propSchema || typeof propSchema !== 'object') return 'value';

    // Handle enum
    if (propSchema.enum && Array.isArray(propSchema.enum) && propSchema.enum.length > 0) {
      return propSchema.enum[0];
    }

    // Handle $ref (basic)
    if (propSchema.$ref) {
      return { '$ref': propSchema.$ref };
    }

    // Handle anyOf/oneOf — pick first
    if (propSchema.anyOf && Array.isArray(propSchema.anyOf)) {
      return App._generateMockValue(propSchema.anyOf[0]);
    }
    if (propSchema.oneOf && Array.isArray(propSchema.oneOf)) {
      return App._generateMockValue(propSchema.oneOf[0]);
    }

    switch (propSchema.type) {
      case 'object':
        return App._generateMockData(propSchema);
      case 'array':
        var item = propSchema.items ? App._generateMockValue(propSchema.items) : 'item';
        return [item];
      case 'string':
        if (propSchema.format === 'date') return '2024-01-15';
        if (propSchema.format === 'date-time') return '2024-01-15T10:30:00Z';
        if (propSchema.format === 'email') return 'user@example.com';
        if (propSchema.format === 'uri') return 'https://example.com';
        if (propSchema.format === 'uuid') return '550e8400-e29b-41d4-a716-446655440000';
        return 'sample_text';
      case 'integer':
        if (propSchema.minimum !== undefined) return propSchema.minimum;
        if (propSchema.maximum !== undefined) return Math.min(42, propSchema.maximum);
        return 42;
      case 'number':
        if (propSchema.minimum !== undefined) return propSchema.minimum + 0.5;
        return 3.14;
      case 'boolean':
        return true;
      case 'null':
        return null;
      default:
        return 'value';
    }
  },

  /**
   * Create intentionally broken JSON output to demonstrate the fixer.
   * @param {object} schema
   * @returns {string|null} Malformed JSON string
   * @private
   */
  _createBrokenOutput(schema) {
    var data = App._generateMockData(schema);
    if (!data) return null;

    var json = JSON.stringify(data, null, 2);

    // 1. Replace first double-quoted string value with single quotes
    json = json.replace(/: "([^"]+)"/, function (match, p1) {
      if (p1.indexOf('"') === -1) {
        return ": '" + p1 + "'";
      }
      return match;
    });

    // 2. Use Python-style booleans (True/False instead of true/false)
    json = json.replace(/: true/g, ': True');
    json = json.replace(/: false/g, ': False');

    // 3. Add trailing comma before the final closing brace
    var lines = json.split('\n');
    for (var i = lines.length - 2; i >= 1; i--) {
      var trimmed = lines[i].trim();
      if (trimmed && !trimmed.endsWith(',') && !trimmed.endsWith('[') && !trimmed.endsWith('{')) {
        lines[i] = lines[i] + ',';
        break;
      }
    }
    json = lines.join('\n');

    return json;
  },

  // ==================== Utilities ====================

  /**
   * Show an alert in a result area.
   * @param {string} elementId - Target element ID
   * @param {string} type - 'success', 'error', or 'warning'
   * @param {string} message - Alert message
   */
  _showAlert(elementId, type, message) {
    var el = document.getElementById(elementId);
    if (!el) return;
    var cls = type === 'success' ? 'alert-success' :
              type === 'error' ? 'alert-error' : 'alert-warning';
    el.innerHTML = '<div class="alert ' + cls + '">' + this._escapeHtml(message) + '</div>';
  },

  /**
   * Copy the text content of an element to the clipboard.
   * @param {string} elementId - ID of the element whose text to copy
   * @param {Event} [event] - Optional click event to identify triggering button
   */
  copyToClipboard(elementId, event) {
    var el = document.getElementById(elementId);
    if (!el) return;
    var text = el.textContent || el.innerText || '';
    if (!text) return;

    var triggerBtn = event && event.target
      ? (event.target.closest ? event.target.closest('.copy-btn') : event.target)
      : null;

    function flashCopied(btn) {
      if (!btn) return;
      var originalText = btn.textContent;
      btn.textContent = 'Copied!';
      btn.classList.add('copied');
      setTimeout(function () {
        btn.textContent = originalText;
        btn.classList.remove('copied');
      }, 1500);
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () {
        flashCopied(triggerBtn);
      }).catch(function () {
        App._fallbackCopy(text);
        flashCopied(triggerBtn);
      });
    } else {
      App._fallbackCopy(text);
      flashCopied(triggerBtn);
    }
  },

  /**
   * Fallback copy method using textarea select.
   * @private
   */
  _fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand('copy');
    } catch (e) { /* ignore */ }
    document.body.removeChild(ta);
  },

  /**
   * Escape HTML special characters.
   * @param {string} str
   * @returns {string}
   */
  _escapeHtml(str) {
    if (typeof str !== 'string') return String(str);
    return str.replace(/&/g, '&amp;')
              .replace(/</g, '&lt;')
              .replace(/>/g, '&gt;')
              .replace(/"/g, '&quot;')
              .replace(/'/g, '&#039;');
  }
};

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', function () {
  App.init();
});
