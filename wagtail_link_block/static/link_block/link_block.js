/* global window, document */
(function() {
    'use strict';

    // For Links, only show the selected field types.  So if 'Page Link' is selected,
    // only show the Page Chooser.  If URL field, only show the URL field. Etc.

    function setRelatedFieldsVisibility(link_type_selector) {
        const value = link_type_selector.value;
        const parent = link_type_selector.closest('.link_block'),
            page_link = parent.querySelector('.page_link_field'),
            page_querystring_link = parent.querySelector('.page_querystring_link_field'),
            page_anchor_link = parent.querySelector('.page_anchor_link_field'),
            file_link = parent.querySelector('.file_link_field'),
            custom_url_link = parent.querySelector('.custom_url_link_field'),
            anchor_link = parent.querySelector('.anchor_link_field'),
            new_window_toggle = parent.querySelector('.new_window_link_field'),
            email_address = parent.querySelector('.email_link_field'),
            phone_link = parent.querySelector('.phone_link_field');

        // first hide all
        page_link.classList.add('link-block__hidden');
        // Projects with an overridden admin template may not have these fields.
        if (page_querystring_link) {
            page_querystring_link.classList.add('link-block__hidden');
        }
        if (page_anchor_link) {
            page_anchor_link.classList.add('link-block__hidden');
        }
        file_link.classList.add('link-block__hidden');
        custom_url_link.classList.add('link-block__hidden');
        anchor_link.classList.add('link-block__hidden');
        new_window_toggle.classList.add('link-block__hidden');
        email_address.classList.add('link-block__hidden');
        phone_link.classList.add('link-block__hidden');

        // display the one
        if (value === 'page') {
            page_link.classList.remove('link-block__hidden');
            if (page_querystring_link) {
                page_querystring_link.classList.remove('link-block__hidden');
            }
            if (page_anchor_link) {
                page_anchor_link.classList.remove('link-block__hidden');
            }
            new_window_toggle.classList.remove('link-block__hidden');
        } else if (value === 'file') {
            file_link.classList.remove('link-block__hidden');
            new_window_toggle.classList.remove("link-block__hidden");
        } else if (value === 'custom_url') {
            custom_url_link.classList.remove('link-block__hidden');
            new_window_toggle.classList.remove('link-block__hidden');
        } else if (value === 'anchor') {
            anchor_link.classList.remove('link-block__hidden');
            new_window_toggle.classList.remove('link-block__hidden');
        } else if (value === 'email') {
            email_address.classList.remove('link-block__hidden');
        } else if (value === 'phone') {
            phone_link.classList.remove('link-block__hidden');
        } else {
          // I don't know what to display here.
        }
    }

    // Runs for every LinkBlock as it renders, including blocks added or duplicated after page load
    class LinkBlockDefinition extends window.wagtailStreamField.blocks.StructBlockDefinition {
        render(placeholder, prefix, initialState, initialError) {
            const block = super.render(placeholder, prefix, initialState, initialError);
            const link_type_selector = block.childBlocks.link_to.widget.input;

            setRelatedFieldsVisibility(link_type_selector);
            link_type_selector.addEventListener('change', () => {
                setRelatedFieldsVisibility(link_type_selector);
            });

            // Wagtail summarises a collapsed block with the first child that has a value, which
            // can be a hidden field - e.g. "No" from the new window toggle. Use the selected
            // link's value (page title, email, etc.) instead, or nothing.
            block.getTextLabel = (opts) => {
                const link_field = block.childBlocks[link_type_selector.value];
                return link_field && link_field.getTextLabel ? link_field.getTextLabel(opts) : null;
            };
            return block;
        }
    }

    window.telepath.register('wagtail_link_block.blocks.LinkBlock', LinkBlockDefinition);

})();
