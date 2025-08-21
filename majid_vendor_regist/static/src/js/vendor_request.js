odoo.define('majid_vendor_regist.vendor_request', function (require) {
'use strict';

var publicWidget = require('web.public.widget');

publicWidget.registry.VendorRequestForm = publicWidget.Widget.extend({
    selector: '.vendor-request-form',
    events: {
        'click .btn-add-contact': '_onAddContact',
        'click .btn-remove-contact': '_onRemoveContact',
    },

    start: function () {
        this.contactCount = 2; // Starting with 2 contacts
        return this._super.apply(this, arguments);
    },

    _onAddContact: function (ev) {
        ev.preventDefault();
        this.contactCount++;
        var $newContact = this._createContactSection(this.contactCount);
        $(ev.currentTarget).closest('.contact-section').after($newContact);
    },

    _onRemoveContact: function (ev) {
        ev.preventDefault();
        $(ev.currentTarget).closest('.contact-section').remove();
    },

    _onNpwpInput: function (ev) {
            let value = ev.target.value.replace(/\D/g, '');
            if (value.length <= 15) {
                // Format: XX.XXX.XXX.X-XXX.XXX
                let formatted = value.replace(/(\d{2})(\d{3})(\d{3})(\d{1})(\d{3})(\d{3})/, '$1.$2.$3.$4-$5.$6');
                ev.target.value = formatted;
            }
        },

    _createContactSection: function (number) {
        return $(`
            <div class="contact-section" id="contact-${number}">
                <h6>Contact-${number}
                    <button type="button" class="btn btn-sm btn-danger float-right btn-remove-contact">
                        <i class="fa fa-trash"></i>
                    </button>
                </h6>
                <div class="row mb-3">
                    <div class="col-md-6">
                        <label class="form-label">Name</label>
                        <input type="text" class="form-control" name="contact_name"/>
                    </div>
                    <div class="col-md-6">
                        <label class="form-label">Email</label>
                        <input type="email" class="form-control" name="contact_email"/>
                    </div>
                </div>
                <div class="row mb-3">
                    <div class="col-md-6">
                        <label class="form-label">Phone</label>
                        <input type="text" class="form-control" name="contact_phone"/>
                    </div>
                    <div class="col-md-6">
                        <button type="button" class="btn btn-info btn-add-contact mt-4">
                            Add Another Contact
                        </button>
                    </div>
                </div>
            </div>
        `);
    },
});

});