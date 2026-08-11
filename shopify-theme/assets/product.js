/**
 * D2C Boost - Product Page JavaScript (Phase 4)
 * Handles variant selection, price updates, and form submission
 * Vanilla JavaScript - No dependencies
 */

(function() {
  'use strict';

  /**
   * Variant Picker Class
   * Manages variant selection, availability, and state updates
   */
  class VariantPicker {
    constructor(container) {
      this.container = container;
      this.productId = container.dataset.productId;
      this.variantData = JSON.parse(container.querySelector('[data-variant-data]')?.textContent || '[]');
      this.optionData = JSON.parse(container.querySelector('[data-option-data]')?.textContent || '{}');
      
      this.selectedOptions = {};
      this.currentVariantId = null;
      this.currentVariant = null;
      
      this.init();
    }

    init() {
      // Initialize selected options from data
      if (this.optionData.selectedOptions) {
        this.optionData.selectedOptions.forEach((option, index) => {
          const optionName = this.optionData.optionNames[index];
          this.selectedOptions[optionName] = option;
        });
      }

      // Find initial variant
      this.updateCurrentVariant();
      
      // Bind event listeners
      this.bindEvents();
      
      // Initial UI update
      this.updateUI();
    }

    bindEvents() {
      // Button clicks (for button/swatch style)
      this.container.querySelectorAll('[data-option-button]').forEach(button => {
        button.addEventListener('click', (e) => this.handleOptionClick(e));
      });

      // Select changes (for dropdown style)
      this.container.querySelectorAll('[data-option-select]').forEach(select => {
        select.addEventListener('change', (e) => this.handleSelectChange(e));
      });

      // Keyboard navigation for buttons
      this.container.querySelectorAll('[data-option-button]').forEach(button => {
        button.addEventListener('keydown', (e) => this.handleKeydown(e));
      });
    }

    handleOptionClick(e) {
      const button = e.currentTarget;
      const optionIndex = parseInt(button.dataset.optionIndex);
      const optionName = button.dataset.optionName;
      const value = button.dataset.value;
      const isAvailable = button.dataset.available === 'true';

      if (!isAvailable) return;

      // Update selected option
      this.selectedOptions[optionName] = value;

      // Update button states
      this.updateButtonStates(optionIndex, value);

      // Find matching variant
      this.updateCurrentVariant();

      // Update URL and UI
      this.updateURL();
      this.updateUI();

      // Announce to screen readers
      this.announceChange(optionName, value);
    }

    handleSelectChange(e) {
      const select = e.currentTarget;
      const optionIndex = parseInt(select.dataset.optionIndex);
      const optionName = select.dataset.optionName;
      const value = select.value;

      // Update selected option
      this.selectedOptions[optionName] = value;

      // Find matching variant
      this.updateCurrentVariant();

      // Update URL and UI
      this.updateURL();
      this.updateUI();

      // Announce to screen readers
      this.announceChange(optionName, value);
    }

    handleKeydown(e) {
      const button = e.currentTarget;
      const optionGroup = button.closest('[role="radiogroup"]');
      
      if (!optionGroup) return;

      const buttons = Array.from(optionGroup.querySelectorAll('[data-option-button]:not([disabled])'));
      const currentIndex = buttons.indexOf(button);

      let targetButton;

      switch (e.key) {
        case 'ArrowLeft':
        case 'ArrowUp':
          e.preventDefault();
          targetButton = buttons[currentIndex - 1] || buttons[buttons.length - 1];
          targetButton?.focus();
          break;

        case 'ArrowRight':
        case 'ArrowDown':
          e.preventDefault();
          targetButton = buttons[currentIndex + 1] || buttons[0];
          targetButton?.focus();
          break;

        case ' ':
        case 'Enter':
          e.preventDefault();
          button.click();
          break;
      }
    }

    updateButtonStates(optionIndex, selectedValue) {
      const optionContainer = this.container.querySelector(`[data-option-index="${optionIndex}"]`);
      if (!optionContainer) return;

      optionContainer.querySelectorAll('[data-option-button]').forEach(btn => {
        const isActive = btn.dataset.value === selectedValue;
        btn.classList.toggle('d2c-variant-picker__button--active', isActive);
        btn.setAttribute('aria-pressed', isActive);
      });
    }

    updateCurrentVariant() {
      // Convert selected options to array in correct order
      const optionNames = this.optionData.optionNames || [];
      const selectedValues = optionNames.map(name => this.selectedOptions[name] || '');

      // Find matching variant
      this.currentVariant = this.variantData.find(variant => {
        return variant.options.every((option, index) => option === selectedValues[index]);
      });

      if (this.currentVariant) {
        this.currentVariantId = this.currentVariant.id;
        
        // Update hidden input
        const variantInput = this.container.querySelector('[data-variant-id-input]');
        if (variantInput) {
          variantInput.value = this.currentVariantId;
        }
      }
    }

    updateURL() {
      if (!this.currentVariantId) return;

      const url = new URL(window.location.href);
      url.searchParams.set('variant', this.currentVariantId);

      // Use History API to update without reload
      window.history.replaceState({ path: url.toString() }, '', url.toString());
    }

    updateUI() {
      if (!this.currentVariant) return;

      // Dispatch custom event for other components to listen
      this.container.dispatchEvent(new CustomEvent('variant:change', {
        bubbles: true,
        detail: {
          variant: this.currentVariant,
          productId: this.productId
        }
      }));
    }

    announceChange(optionName, value) {
      const statusRegion = document.querySelector('[data-product-status]');
      if (statusRegion) {
        statusRegion.textContent = `${optionName}: ${value}`;
        
        // Clear after announcement
        setTimeout(() => {
          statusRegion.textContent = '';
        }, 1000);
      }
    }

    getSelectedVariant() {
      return this.currentVariant;
    }
  }

  /**
   * Initialize all variant pickers on page
   */
  function initVariantPickers() {
    document.querySelectorAll('[data-variant-picker]').forEach(container => {
      new VariantPicker(container);
    });
  }

  // Initialize on DOM ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initVariantPickers);
  } else {
    initVariantPickers();
  }

  // Export for external use
  window.D2C = window.D2C || {};
  window.D2C.VariantPicker = VariantPicker;

})();
