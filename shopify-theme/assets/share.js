/**
 * D2C Boost - Share Functionality JavaScript (Phase 4)
 * Handles product sharing with native share API and copy link
 * Vanilla JavaScript - No dependencies
 */

(function() {
  'use strict';

  /**
   * Share Class
   * Manages product sharing functionality
   */
  class Share {
    constructor(container) {
      this.container = container;
      if (!this.container) return;
      
      this.trigger = container.querySelector('[data-share-trigger]');
      this.dropdown = container.querySelector('[data-share-dropdown]');
      this.copyButton = container.querySelector('[data-copy-link]');
      this.nativeShareButton = container.querySelector('[data-native-share]');
      this.successMessage = container.querySelector('[data-share-success]');
      this.urlInput = container.querySelector('[data-share-url]');
      
      this.isOpen = false;
      
      this.init();
    }

    init() {
      this.bindEvents();
    }

    bindEvents() {
      // Toggle dropdown
      if (this.trigger) {
        this.trigger.addEventListener('click', () => this.toggle());
      }

      // Copy link
      if (this.copyButton) {
        this.copyButton.addEventListener('click', () => this.copyLink());
      }

      // Native share
      if (this.nativeShareButton) {
        this.nativeShareButton.addEventListener('click', () => this.nativeShare());
      }

      // Close on outside click
      document.addEventListener('click', (e) => this.handleOutsideClick(e));

      // Close on escape
      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && this.isOpen) {
          this.close();
        }
      });
    }

    toggle() {
      if (this.isOpen) {
        this.close();
      } else {
        this.open();
      }
    }

    open() {
      if (!this.dropdown) return;
      
      this.dropdown.style.display = 'block';
      this.trigger?.setAttribute('aria-expanded', 'true');
      this.isOpen = true;
      
      // Focus first option
      const firstOption = this.dropdown.querySelector('[data-copy-link], [data-native-share]');
      firstOption?.focus();
    }

    close() {
      if (!this.dropdown) return;
      
      this.dropdown.style.display = 'none';
      this.trigger?.setAttribute('aria-expanded', 'false');
      this.isOpen = false;
    }

    handleOutsideClick(e) {
      if (!this.isOpen) return;
      
      const isClickInside = this.container.contains(e.target);
      const isClickOnTrigger = this.trigger?.contains(e.target);
      
      if (!isClickInside && !isClickOnTrigger) {
        this.close();
      }
    }

    async copyLink() {
      const url = this.urlInput?.value || window.location.href;
      
      try {
        await navigator.clipboard.writeText(url);
        this.showSuccess();
      } catch (err) {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = url;
        textArea.style.position = 'fixed';
        textArea.style.left = '-9999px';
        document.body.appendChild(textArea);
        textArea.select();
        
        try {
          document.execCommand('copy');
          this.showSuccess();
        } catch (fallbackErr) {
          console.error('Failed to copy link:', fallbackErr);
        }
        
        document.body.removeChild(textArea);
      }
      
      this.close();
    }

    async nativeShare() {
      const url = this.urlInput?.value || window.location.href;
      const title = document.title;
      
      if (navigator.share) {
        try {
          await navigator.share({
            title: title,
            url: url
          });
        } catch (err) {
          // User cancelled or share failed
          if (err.name !== 'AbortError') {
            console.error('Native share failed:', err);
          }
        }
      } else {
        // Fallback to copy
        this.copyLink();
      }
    }

    showSuccess() {
      if (!this.successMessage) return;
      
      this.successMessage.style.display = 'block';
      
      setTimeout(() => {
        this.successMessage.style.display = 'none';
      }, 2000);
    }
  }

  /**
   * Initialize all share components on page
   */
  function initShares() {
    document.querySelectorAll('[data-share]').forEach(container => {
      new Share(container);
    });
  }

  // Initialize on DOM ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initShares);
  } else {
    initShares();
  }

  // Export for external use
  window.D2C = window.D2C || {};
  window.D2C.Share = Share;

})();
