function echo = simulate_free_field_echoes(chirp, sonar_position, targets, varargin)
%SIMULATE_FREE_FIELD_ECHOES Simulate delayed point-target echoes in free field.

p = inputParser;
p.addParameter('SpreadingModel', 'inverse_square', @(x) ischar(x) || isstring(x));
p.addParameter('NoiseStd', 0.0, @(x) isnumeric(x) && isscalar(x) && x >= 0);
p.addParameter('Rng', [], @(x) isempty(x) || isa(x, 'RandStream') || isnumeric(x));
p.parse(varargin{:});

spreading_model = lower(char(p.Results.SpreadingModel));
noise_std = p.Results.NoiseStd;
rng_value = p.Results.Rng;

if isempty(targets)
    error('ivvq_sonar:simulate_free_field_echoes:NoTargets', ...
        'At least one target must be provided.');
end

if noise_std < 0
    error('ivvq_sonar:simulate_free_field_echoes:NegativeNoise', ...
        'noise_std must be nonnegative.');
end

validateattributes(chirp.samples, {'numeric'}, {'vector', 'nonempty'});
validateattributes(chirp.time, {'numeric'}, {'vector', 'nonempty'});

sound_speed = chirp.parameters.sound_speed;
sample_rate = chirp.parameters.sample_rate;
dt = 1.0 / sample_rate;

range_values = zeros(numel(targets), 1);
delay_values = zeros(numel(targets), 1);
delay_sample_values = zeros(numel(targets), 1);
amplitude_values = complex(zeros(numel(targets), 1));

for index = 1:numel(targets)
    target = targets(index);
    range_value = ivvq_sonar.distance(sonar_position, target.position);
    delay_value = ivvq_sonar.two_way_delay_from_range(range_value, sound_speed);
    delay_sample = round(delay_value * sample_rate);
    amplitude = target.reflectivity .* ivvq_sonar.spreading_amplitude(range_value, spreading_model);

    range_values(index) = range_value;
    delay_values(index) = delay_value;
    delay_sample_values(index) = delay_sample;
    amplitude_values(index) = amplitude;
end

max_delay = max(delay_sample_values);
n_samples = numel(chirp.samples) + max_delay;
is_real_signal = isreal(chirp.samples);
has_complex_reflectivity = any(arrayfun(@(target) ~isreal(target.reflectivity), targets));
if is_real_signal && ~has_complex_reflectivity
    samples = zeros(n_samples, 1);
else
    samples = complex(zeros(n_samples, 1));
end

for index = 1:numel(targets)
    delay_sample = delay_sample_values(index);
    amplitude = amplitude_values(index);
    chirp_length = numel(chirp.samples);
    samples_range = delay_sample + (1:chirp_length);
    samples(samples_range) = samples(samples_range) + amplitude .* chirp.samples(:);
end

if noise_std > 0
    if isempty(rng_value)
        noise_real = noise_std .* randn(size(samples));
        if is_real_signal && ~has_complex_reflectivity
            samples = samples + noise_real;
        else
            samples = samples + noise_real + 1i .* noise_std .* randn(size(samples));
        end
    elseif isa(rng_value, 'RandStream')
        if is_real_signal && ~has_complex_reflectivity
            samples = samples + noise_std .* randn(rng_value, size(samples));
        else
            samples = samples + noise_std .* randn(rng_value, size(samples)) + 1i .* noise_std .* randn(rng_value, size(samples));
        end
    else
        rng(rng_value);
        if is_real_signal && ~has_complex_reflectivity
            samples = samples + noise_std .* randn(size(samples));
        else
            samples = samples + noise_std .* randn(size(samples)) + 1i .* noise_std .* randn(size(samples));
        end
    end
end

echo = struct();
echo.time = (0:n_samples-1).' .* dt;
echo.samples = samples;
echo.ranges = range_values;
echo.delays = delay_values;
echo.delay_samples = delay_sample_values;
echo.amplitudes = amplitude_values;
end
