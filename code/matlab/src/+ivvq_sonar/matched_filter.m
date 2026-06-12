function y = matched_filter(received, reference)
%MATCHED_FILTER Correlate a received signal with a reference pulse.

if ~isvector(received) || ~isvector(reference)
    error('ivvq_sonar:matched_filter:NonVectorInput', ...
        'received and reference must be one-dimensional.');
end

received = received(:);
reference = reference(:);

if isempty(received) || isempty(reference)
    error('ivvq_sonar:matched_filter:EmptyInput', ...
        'received and reference must not be empty.');
end

y = conv(received, flipud(conj(reference)));
end
