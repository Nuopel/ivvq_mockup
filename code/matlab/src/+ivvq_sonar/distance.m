function value = distance(a, b)
%DISTANCE Euclidean distance between two 3D position-like values.

a_array = local_as_array(a);
b_array = local_as_array(b);
value = norm(b_array - a_array);
end

function array = local_as_array(point)
if isstruct(point) && all(isfield(point, {'x', 'y', 'z'}))
    array = [point.x; point.y; point.z];
elseif isnumeric(point) && numel(point) == 3
    array = point(:);
else
    error('ivvq_sonar:distance:InvalidPoint', ...
        'Inputs must be 3D position-like values.');
end
end

