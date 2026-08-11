/**
 * D2C Boost - Sticky Add-to-Cart Bar JavaScript (Phase 4)
 * Shows sticky bar when scrolling past product form
 * Uses IntersectionObserver for performance
 * Vanilla JavaScript - No dependencies
 */

(function() {
  'use strict';

  /**
   * Sticky Bar Class
   * Manages sticky add-to-cart bar visibility and behavior
   */
  class StickyBar {
    constructor(container) {
      this.container = container;
      if (!this.container) return;
      
      this.productSection = document.querySelector('[data-product-section]');
      this.productForm = document.querySelector('.d2c-product__form-wrapper') || this.productSection;
      this.priceElement = this.container.querySelector('[data-sticky-price]');
      this.addButton = this.container.querySelector('[data-sticky-add-to-cart]');
      this.buttonText = this.container.querySelector('[data-button-text]');
      
      this.isVisible = false;
      this.observer = null;
      
      this.init();
    }

    init() {
      if (!this.productForm) return;
      
      // Bind events
      this.bindEvents();
      
      // Setup IntersectionObserver
      this.setupObserver();
    }

    bindEvents() {
      // Add to cart button click
      if (this.addButton) {
        this.addButton.addEventListener('click', () => this.handleAddToCart());
      }

      // Listen for variant changes to update price
      document.addEventListener('variant:change', (e) => {
        this.updatePrice(e.detail.variant);
      });

      // Listen for quantity changes
      document.addEventListener('quantity:change', (e) => {
        this.currentQuantity = e.detail.quantity;
      });
    }

    setupObserver() {
      // Create observer to detect when product form leaves viewport
      const options = {
        root: null,
        rootMargin: '-100px 0px 0px 0px', // Trigger when top of form is 100px above viewport
        threshold: 0
      };

      this.observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
          // Show sticky bar when product form is NOT in view (scrolling past it)
          if (!entry.isIntersecting && !this.isVisible) {
            this.show();
          } else if (entry.isIntersecting && this.isVisible) {
            this.hide();
          }
        });
      }, options);

      // Observe the product form
      this.observer.observe(this.productForm);
    }

    show() {
      this.container.style.visibility = 'visible';
      this.container.style.transform = 'translateY(0)';
      this.container.setAttribute('aria-hidden', 'false');
      this.isVisible = true;
    }

    hide() {
      this.container.style.visibility = 'hidden';
      this.container.style.transform = 'translateY(100%)';
      this.container.setAttribute('aria-hidden', 'true');
      this.isVisible = false;
    }

    updatePrice(variant) {
      if (!variant || !this.priceElement) return;
      
      // Format price using Shopify's money format
      const formattedPrice = this.formatMoney(variant.price);
      this.priceElement.innerHTML = formattedPrice;
    }

    formatMoney(cents) {
      // Simple money formatter - should match theme's money format
      const amount = (cents / 100).toFixed(2);
      return `$${amount}`;
    }

    handleAddToCart() {
      // Find the main product form and trigger submission
      const mainForm = document.querySelector(`#product-form-${this.container.dataset.productId}`);
      
      if (mainForm) {
        // Update form with current variant and quantity
        const variantInput = mainForm.querySelector('[data-variant-id]');
        const quantityInput = mainForm.querySelector('[data-quantity-input]');
        
        if (variantInput && this.currentVariantId) {
          variantInput.value = this.currentVariantId;
        }
        
        if (quantityInput && this.currentQuantity) {
          quantityInput.value = this.currentQuantity;
        }
        
        // Submit the form
        mainForm.submit();
      }
    }

    destroy() {
      if (this.observer) {
        this.observer.disconnect();
      }
    }
  }

  /**
   * Initialize sticky bars on page
   */
  function initStickyBars() {
    document.querySelectorAll('[data-sticky-bar]').forEach(container => {
      new StickyBar(container);
    });
  }

  // Initialize on DOM ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initStickyBars);
  } else {
    initStickyBars();
  }

  // Export for external use
  window.D2C = window.D2C || {};
  window.D2C.StickyBar = StickyBar;

})();
