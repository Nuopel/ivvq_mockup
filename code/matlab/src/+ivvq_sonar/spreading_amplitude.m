function amplitude = spreading_amplitude(range_m, spreading_model)
%SPREADING_AMPLITUDE Return a simple range-dependent amplitude law.

if nargin < 2 || isempty(spreading_model)
    spreading_model = 'inverse_square';
end

validateattributes(range_m, {'numeric'}, {'real', 'finite', 'nonnegative'});
spreading_model = lower(char(spreading_model));

switch spreading_model
    case 'none'
        amplitude = ones(size(range_m));
    case 'inverse_square'
        amplitude = 1.0 ./ max(range_m, eps).^2;
    otherwise
        error('ivvq_sonar:spreading_amplitude:UnsupportedModel', ...
            'Unsupported spreading model: %s.', spreading_model);
end
end

