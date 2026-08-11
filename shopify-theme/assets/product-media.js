/**
 * D2C Boost - Product Media Gallery JavaScript (Phase 4)
 * Handles image gallery, thumbnails, zoom, and navigation
 * Vanilla JavaScript - No dependencies
 */

(function() {
  'use strict';

  /**
   * Product Media Gallery Class
   * Manages media display, thumbnails, and zoom functionality
   */
  class ProductMediaGallery {
    constructor(container) {
      this.container = container;
      this.viewer = container.querySelector('[data-media-viewer]');
      this.mainMedia = container.querySelector('[data-media-main]');
      this.thumbnails = container.querySelectorAll('[data-thumbnail]');
      this.prevButton = container.querySelector('[data-media-prev]');
      this.nextButton = container.querySelector('[data-media-next]');
      this.zoomModal = container.querySelector('[data-zoom-modal]');
      this.position = container.dataset.position || 'left';
      
      this.currentIndex = 0;
      this.mediaElements = [];
      this.isTouchDevice = 'ontouchstart' in window || navigator.maxTouchPoints > 0;
      
      this.init();
    }

    init() {
      // Collect all media elements
      this.collectMediaElements();
      
      // Bind event listeners
      this.bindEvents();
      
      // Initialize touch gestures for mobile
      if (this.isTouchDevice) {
        this.initTouchGestures();
      }
      
      // Set initial state
      this.updateActiveThumbnail();
    }

    collectMediaElements() {
      // Get all media from thumbnails (they represent all available media)
      this.thumbnails.forEach((thumb, index) => {
        const mediaId = thumb.dataset.mediaId;
        this.mediaElements.push({
          id: mediaId,
          element: thumb,
          index: index
        });
      });
    }

    bindEvents() {
      // Thumbnail clicks
      this.thumbnails.forEach((thumb, index) => {
        thumb.addEventListener('click', () => this.selectMedia(index));
        thumb.addEventListener('keydown', (e) => this.handleThumbnailKeydown(e, index));
      });

      // Navigation buttons
      if (this.prevButton) {
        this.prevButton.addEventListener('click', () => this.navigate(-1));
      }
      
      if (this.nextButton) {
        this.nextButton.addEventListener('click', () => this.navigate(1));
      }

      // Zoom toggle
      const zoomToggle = this.container.querySelector('[data-zoom-toggle]');
      if (zoomToggle) {
        zoomToggle.addEventListener('click', () => this.openZoom());
      }

      // Zoom close
      const zoomClose = this.container.querySelector('[data-zoom-close]');
      if (zoomClose) {
        zoomClose.addEventListener('click', () => this.closeZoom());
      }

      // Keyboard navigation
      document.addEventListener('keydown', (e) => this.handleGlobalKeydown(e));
    }

    initTouchGestures() {
      let startX = 0;
      let startY = 0;
      let isSwiping = false;

      if (!this.viewer) return;

      this.viewer.addEventListener('touchstart', (e) => {
        startX = e.touches[0].clientX;
        startY = e.touches[0].clientY;
        isSwiping = true;
      }, { passive: true });

      this.viewer.addEventListener('touchmove', (e) => {
        if (!isSwiping) return;
        
        const diffX = startX - e.touches[0].clientX;
        const diffY = Math.abs(startY - e.touches[0].clientY);
        
        // Only swipe horizontally if horizontal movement is greater
        if (Math.abs(diffX) > diffY && Math.abs(diffX) > 30) {
          e.preventDefault();
        }
      }, { passive: false });

      this.viewer.addEventListener('touchend', (e) => {
        if (!isSwiping) return;
        
        const endX = e.changedTouches[0].clientX;
        const diffX = startX - endX;
        
        if (Math.abs(diffX) > 50) {
          if (diffX > 0) {
            this.navigate(1); // Swipe left -> next
          } else {
            this.navigate(-1); // Swipe right -> previous
          }
        }
        
        isSwiping = false;
      });
    }

    selectMedia(index) {
      if (index < 0 || index >= this.mediaElements.length) return;
      
      this.currentIndex = index;
      this.updateMainMedia();
      this.updateActiveThumbnail();
      this.updateNavigationButtons();
      
      // Announce to screen readers
      this.announceMediaChange(index);
    }

    navigate(direction) {
      const newIndex = this.currentIndex + direction;
      
      if (newIndex >= 0 && newIndex < this.mediaElements.length) {
        this.selectMedia(newIndex);
      } else if (newIndex < 0) {
        // Loop to last
        this.selectMedia(this.mediaElements.length - 1);
      } else {
        // Loop to first
        this.selectMedia(0);
      }
    }

    updateMainMedia() {
      const currentThumb = this.thumbnails[this.currentIndex];
      if (!currentThumb || !this.mainMedia) return;

      // For now, we'll just scroll the thumbnail into view
      // In a full implementation, you'd swap the main media source
      currentThumb.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'center' });
    }

    updateActiveThumbnail() {
      this.thumbnails.forEach((thumb, index) => {
        const isActive = index === this.currentIndex;
        thumb.classList.toggle('d2c-product-media__thumbnail--active', isActive);
        thumb.setAttribute('aria-selected', isActive);
        thumb.setAttribute('tabindex', isActive ? '0' : '-1');
      });
    }

    updateNavigationButtons() {
      if (this.prevButton) {
        this.prevButton.style.visibility = 'visible';
      }
      if (this.nextButton) {
        this.nextButton.style.visibility = 'visible';
      }
    }

    handleThumbnailKeydown(e, index) {
      switch (e.key) {
        case 'ArrowLeft':
        case 'ArrowUp':
          e.preventDefault();
          const prevIndex = index > 0 ? index - 1 : this.thumbnails.length - 1;
          this.thumbnails[prevIndex]?.focus();
          break;
          
        case 'ArrowRight':
        case 'ArrowDown':
          e.preventDefault();
          const nextIndex = index < this.thumbnails.length - 1 ? index + 1 : 0;
          this.thumbnails[nextIndex]?.focus();
          break;
          
        case ' ':
        case 'Enter':
          e.preventDefault();
          this.selectMedia(index);
          break;
      }
    }

    handleGlobalKeydown(e) {
      if (!this.zoomModal || this.zoomModal.style.display === 'none') return;

      switch (e.key) {
        case 'Escape':
          this.closeZoom();
          break;
      }
    }

    openZoom() {
      if (!this.zoomModal) return;

      this.zoomModal.style.display = 'block';
      this.zoomModal.setAttribute('aria-hidden', 'false');
      document.body.style.overflow = 'hidden';
      
      // Focus trap
      const closeButton = this.zoomModal.querySelector('[data-zoom-close]');
      closeButton?.focus();
    }

    closeZoom() {
      if (!this.zoomModal) return;

      this.zoomModal.style.display = 'none';
      this.zoomModal.setAttribute('aria-hidden', 'true');
      document.body.style.overflow = '';
      
      // Return focus to zoom trigger
      const zoomTrigger = this.container.querySelector('[data-zoom-toggle]');
      zoomTrigger?.focus();
    }

    announceMediaChange(index) {
      const statusRegion = document.querySelector('[data-product-status]');
      if (statusRegion) {
        const total = this.mediaElements.length;
        statusRegion.textContent = `Image ${index + 1} of ${total}`;
        
        setTimeout(() => {
          statusRegion.textContent = '';
        }, 1000);
      }
    }
  }

  /**
   * Initialize all galleries on page
   */
  function initGalleries() {
    document.querySelectorAll('[data-media-gallery]').forEach(container => {
      new ProductMediaGallery(container);
    });
  }

  // Initialize on DOM ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initGalleries);
  } else {
    initGalleries();
  }

  // Export for external use
  window.D2C = window.D2C || {};
  window.D2C.ProductMediaGallery = ProductMediaGallery;

})();
