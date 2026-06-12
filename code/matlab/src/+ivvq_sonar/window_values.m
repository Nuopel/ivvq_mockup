function values = window_values(name, n_samples)
%WINDOW_VALUES Return a simple amplitude window for the reference chirp.

name = lower(char(name));

switch name
    case 'rectangular'
        values = ones(n_samples, 1);
    case 'hann'
        if n_samples == 1
            values = 1;
        else
            idx = (0:n_samples-1).';
            values = 0.5 * (1 - cos(2.0 * pi * idx / (n_samples - 1)));
        end
    otherwise
        error('ivvq_sonar:window_values:UnsupportedWindow', ...
            'Unsupported window: %s.', name);
end
end

