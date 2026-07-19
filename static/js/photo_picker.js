// Photo picker — image preview + remove, shared by create/edit listing forms.
// Operates on any #photoPickerContainer with .pick-card inputs.

document.querySelectorAll('#photoPickerContainer input[type="file"]').forEach(function (input) {
    input.addEventListener('change', function () {
        if (this.files && this.files[0]) {
            const reader = new FileReader();
            const previewId = this.getAttribute('data-preview');
            const iconId = this.getAttribute('data-icon');
            const wrapId = this.getAttribute('data-wrap');
            reader.onload = function (e) {
                document.getElementById(previewId).src = e.target.result;
                document.getElementById(previewId).classList.remove('d-none');
                document.getElementById(iconId).classList.add('d-none');
                document.getElementById(wrapId).classList.add('has-image');
            };
            reader.readAsDataURL(this.files[0]);
        }
    });
});

document.querySelectorAll('#photoPickerContainer .pick-remove').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
        e.stopPropagation();
        const input = document.getElementById(this.getAttribute('data-input'));
        const previewId = input.getAttribute('data-preview');
        const iconId = input.getAttribute('data-icon');
        const wrapId = input.getAttribute('data-wrap');
        input.value = '';
        document.getElementById(previewId).src = '#';
        document.getElementById(previewId).classList.add('d-none');
        document.getElementById(iconId).classList.remove('d-none');
        document.getElementById(wrapId).classList.remove('has-image');
    });
});
