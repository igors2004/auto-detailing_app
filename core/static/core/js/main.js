document.addEventListener('DOMContentLoaded', function () {
    const alerts = document.querySelectorAll('.alert-success, .alert-info');

    alerts.forEach(function (alertElement) {
        setTimeout(function () {
            bootstrap.Alert.getOrCreateInstance(alertElement).close();
        }, 3000);
    });
});