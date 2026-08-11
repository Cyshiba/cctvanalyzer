/**
 * D2C Boost - Accordion JavaScript (Phase 4)
 * Handles accessible accordion/collapsible behavior
 * Vanilla JavaScript - No dependencies
 */

(function() {
  'use strict';

  /**
   * Accordion Class
   * Manages collapsible content sections
   */
  class Accordion {
    constructor(container) {
      this.container = container;
      if (!this.container) return;
      
      this.trigger = container.querySelector('[data-accordion-trigger]');
      this.contentWrapper = container.querySelector('.d2c-accordion__content-wrapper');
      this.content = container.querySelector('.d2c-accordion__content');
      
      this.isExpanded = this.trigger?.getAttribute('aria-expanded') === 'true';
      
      this.init();
    }

    init() {
      this.bindEvents();
    }

    bindEvents() {
      if (this.trigger) {
        this.trigger.addEventListener('click', () => this.toggle());
        this.trigger.addEventListener('keydown', (e) => this.handleKeydown(e));
      }
    }

    toggle() {
      if (this.isExpanded) {
        this.collapse();
      } else {
        this.expand();
      }
    }

    expand() {
      if (!this.contentWrapper || !this.trigger) return;
      
      this.isExpanded = true;
      this.contentWrapper.removeAttribute('hidden');
      this.trigger.setAttribute('aria-expanded', 'true');
      
      // Announce to screen readers
      this.announceState();
    }

    collapse() {
      if (!this.contentWrapper || !this.trigger) return;
      
      this.isExpanded = false;
      this.contentWrapper.setAttribute('hidden', '');
      this.trigger.setAttribute('aria-expanded', 'false');
      
      // Announce to screen readers
      this.announceState();
    }

    handleKeydown(e) {
      switch (e.key) {
        case ' ':
        case 'Enter':
          e.preventDefault();
          this.toggle();
          break;
          
        case 'ArrowDown':
          e.preventDefault();
          if (!this.isExpanded) {
            this.expand();
          }
          // Focus moves to content
          this.content?.focus();
          break;
          
        case 'ArrowUp':
          e.preventDefault();
          if (this.isExpanded) {
            this.collapse();
          }
          break;
      }
    }

    announceState() {
      const statusRegion = document.querySelector('[data-product-status]');
      if (statusRegion) {
        const heading = this.trigger?.querySelector('.d2c-accordion__heading')?.textContent || '';
        const state = this.isExpanded ? 'expanded' : 'collapsed';
        statusRegion.textContent = `${heading} ${state}`;
        
        setTimeout(() => {
          statusRegion.textContent = '';
        }, 1000);
      }
    }
  }

  /**
   * Initialize all accordions on page
   */
  function initAccordions() {
    document.querySelectorAll('[data-accordion]').forEach(container => {
      new Accordion(container);
    });
  }

  // Initialize on DOM ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAccordions);
  } else {
    initAccordions();
  }

  // Export for external use
  window.D2C = window.D2C || {};
  window.D2C.Accordion = Accordion;

})();
