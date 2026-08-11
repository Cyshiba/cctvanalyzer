/**
 * D2C Boost - Quantity Selector JavaScript (Phase 4)
 * Handles quantity input with +/- buttons
 * Vanilla JavaScript - No dependencies
 */

(function() {
  'use strict';

  /**
   * Quantity Selector Class
   * Manages quantity input with increment/decrement buttons
   */
  class QuantitySelector {
    constructor(container) {
      this.container = container;
      this.input = container.querySelector('[data-quantity-input]');
      this.decreaseButton = container.querySelector('[data-quantity-decrease]');
      this.increaseButton = container.querySelector('[data-quantity-increase]');
      
      if (!this.input) return;
      
      this.min = parseInt(this.input.min) || 1;
      this.max = parseInt(this.input.max) || 999;
      this.step = parseInt(this.input.step) || 1;
      
      this.init();
    }

    init() {
      this.bindEvents();
      this.updateButtonStates();
    }

    bindEvents() {
      // Decrease button
      if (this.decreaseButton) {
        this.decreaseButton.addEventListener('click', () => this.decrease());
      }

      // Increase button
      if (this.increaseButton) {
        this.increaseButton.addEventListener('click', () => this.increase());
      }

      // Input change
      this.input.addEventListener('change', () => this.handleInputChange());
      this.input.addEventListener('input', () => this.handleInput());
      
      // Keyboard support
      this.input.addEventListener('keydown', (e) => this.handleKeydown(e));
    }

    decrease() {
      const currentValue = parseInt(this.input.value) || this.min;
      const newValue = Math.max(this.min, currentValue - this.step);
      this.setValue(newValue);
    }

    increase() {
      const currentValue = parseInt(this.input.value) || this.min;
      const newValue = Math.min(this.max, currentValue + this.step);
      this.setValue(newValue);
    }

    setValue(value) {
      const newValue = Math.max(this.min, Math.min(this.max, value));
      this.input.value = newValue;
      this.updateButtonStates();
      this.dispatchChangeEvent();
    }

    handleInputChange() {
      let value = parseInt(this.input.value) || this.min;
      value = Math.max(this.min, Math.min(this.max, value));
      this.input.value = value;
      this.updateButtonStates();
      this.dispatchChangeEvent();
    }

    handleInput() {
      // Allow typing but validate on change
      const value = parseInt(this.input.value) || 0;
      if (value < this.min) {
        this.input.value = this.min;
      }
    }

    handleKeydown(e) {
      switch (e.key) {
        case 'ArrowUp':
          e.preventDefault();
          this.increase();
          break;
          
        case 'ArrowDown':
          e.preventDefault();
          this.decrease();
          break;
      }
    }

    updateButtonStates() {
      const currentValue = parseInt(this.input.value) || this.min;
      
      // Update decrease button
      if (this.decreaseButton) {
        const isDisabled = currentValue <= this.min;
        this.decreaseButton.disabled = isDisabled;
        this.decreaseButton.setAttribute('aria-disabled', isDisabled);
      }
      
      // Update increase button
      if (this.increaseButton) {
        const isDisabled = currentValue >= this.max;
        this.increaseButton.disabled = isDisabled;
        this.increaseButton.setAttribute('aria-disabled', isDisabled);
      }
    }

    dispatchChangeEvent() {
      this.input.dispatchEvent(new Event('change', { bubbles: true }));
      
      // Also dispatch custom event for other components
      this.container.dispatchEvent(new CustomEvent('quantity:change', {
        bubbles: true,
        detail: {
          quantity: parseInt(this.input.value)
        }
      }));
    }
  }

  /**
   * Initialize all quantity selectors on page
   */
  function initQuantitySelectors() {
    document.querySelectorAll('[data-quantity-selector]').forEach(container => {
      new QuantitySelector(container);
    });
  }

  // Initialize on DOM ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initQuantitySelectors);
  } else {
    initQuantitySelectors();
  }

  // Export for external use
  window.D2C = window.D2C || {};
  window.D2C.QuantitySelector = QuantitySelector;

})();
