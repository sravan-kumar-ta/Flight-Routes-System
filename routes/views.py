from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import AirportNodeForm
from .models import AirportNode


from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import AirportNodeForm, PathSearchForm, ShortestRouteForm
from .models import AirportNode


def build_tree(node):
    if not node:
        return None

    left_child = node.children.filter(position='LEFT').first()
    right_child = node.children.filter(position='RIGHT').first()

    return {
        'node': node,
        'left': build_tree(left_child) if left_child else None,
        'right': build_tree(right_child) if right_child else None,
    }


def get_path_from_root(target_node):
    """
    Returns:
    - path_nodes: list of AirportNode objects from root to target
    - total_distance: sum of distance_from_parent along the path
    """
    path_nodes = []
    total_distance = 0

    current = target_node
    while current:
        path_nodes.append(current)
        if current.distance_from_parent:
            total_distance += current.distance_from_parent
        current = current.parent

    path_nodes.reverse()
    return path_nodes, total_distance


def get_path_between_nodes(from_node, to_node):
    """
    Returns:
    - path_nodes: list of AirportNode objects from from_node to to_node
    - total_distance: total distance along the path
    """
    from_root_path, _ = get_path_from_root(from_node)
    to_root_path, _ = get_path_from_root(to_node)

    # Find Lowest Common Ancestor (LCA)
    i = 0
    while i < min(len(from_root_path), len(to_root_path)) and from_root_path[i].id == to_root_path[i].id:
        i += 1

    lca_index = i - 1

    # Nodes from source up to LCA (excluding LCA), reversed
    upward_path = from_root_path[lca_index + 1:]
    upward_path.reverse()

    # Nodes from LCA to target (including LCA)
    downward_path = to_root_path[lca_index:]

    # Full path
    path_nodes = upward_path + downward_path

    # Distance calculation:
    # sum distance_from_parent for all nodes in path except the first node
    total_distance = 0
    for idx in range(1, len(path_nodes)):
        current_node = path_nodes[idx]
        previous_node = path_nodes[idx - 1]

        # If current_node is child of previous_node
        if current_node.parent and current_node.parent.id == previous_node.id:
            total_distance += current_node.distance_from_parent or 0
        # Else previous_node is child of current_node
        elif previous_node.parent and previous_node.parent.id == current_node.id:
            total_distance += previous_node.distance_from_parent or 0

    return path_nodes, total_distance


def find_longest_from_root():
    """
    Returns:
    - longest_node: AirportNode with maximum distance from root
    - path_nodes: list of nodes from root to longest_node
    - total_distance: max distance from root
    """
    nodes = AirportNode.objects.all()

    longest_node = None
    longest_path_nodes = []
    max_distance = -1

    for node in nodes:
        path_nodes, total_distance = get_path_from_root(node)

        if total_distance > max_distance:
            max_distance = total_distance
            longest_node = node
            longest_path_nodes = path_nodes

    return longest_node, longest_path_nodes, max_distance


def home(request):
    if request.method == 'POST':
        form = AirportNodeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Airport node added successfully.")
            return redirect('home')
    else:
        form = AirportNodeForm()

    nodes = AirportNode.objects.select_related('parent').all()
    root = AirportNode.objects.filter(position='ROOT').first()
    tree_data = build_tree(root) if root else None

    context = {
        'form': form,
        'nodes': nodes,
        'tree_data': tree_data,
    }

    # AJAX request from navbar
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' and request.method == 'GET':
        return render(request, 'partials/home_content.html', context)

    return render(request, 'home.html', context)


def path_length_view(request):
    search_form = PathSearchForm()
    result = None

    root = AirportNode.objects.filter(position='ROOT').first()
    tree_data = build_tree(root) if root else None

    if request.method == 'POST':
        search_form = PathSearchForm(request.POST)

        if search_form.is_valid():
            airport_code = search_form.cleaned_data['airport_code']

            try:
                target_node = AirportNode.objects.get(
                    airport_code__iexact=airport_code)

                path_nodes, total_distance = get_path_from_root(target_node)

                result = {
                    'target_node': target_node,
                    'path_nodes': path_nodes,
                    'path_display': " → ".join(node.airport_code for node in path_nodes),
                    'total_distance': total_distance,
                }

            except AirportNode.DoesNotExist:
                search_form.add_error(
                    'airport_code', "Airport node not found.")

    context = {
        'search_form': search_form,
        'result': result,
        'tree_data': tree_data,
    }

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' and request.method == 'GET':
        return render(request, 'partials/path_length_content.html', context)

    return render(request, 'path_length.html', context)


def shortest_route_view(request):
    route_form = ShortestRouteForm()
    result = None

    root = AirportNode.objects.filter(position='ROOT').first()
    tree_data = build_tree(root) if root else None

    if request.method == 'POST':
        route_form = ShortestRouteForm(request.POST)

        if route_form.is_valid():
            from_code = route_form.cleaned_data['from_airport']
            to_code_1 = route_form.cleaned_data['to_airport_1']
            to_code_2 = route_form.cleaned_data['to_airport_2']

            try:
                from_node = AirportNode.objects.get(
                    airport_code__iexact=from_code)
            except AirportNode.DoesNotExist:
                route_form.add_error(
                    'from_airport', "Source airport not found.")
                from_node = None

            try:
                to_node_1 = AirportNode.objects.get(
                    airport_code__iexact=to_code_1)
            except AirportNode.DoesNotExist:
                route_form.add_error(
                    'to_airport_1', "Destination 1 airport not found.")
                to_node_1 = None

            try:
                to_node_2 = AirportNode.objects.get(
                    airport_code__iexact=to_code_2)
            except AirportNode.DoesNotExist:
                route_form.add_error(
                    'to_airport_2', "Destination 2 airport not found.")
                to_node_2 = None

            if from_node and to_node_1 and to_node_2:
                path_1_nodes, distance_1 = get_path_between_nodes(
                    from_node, to_node_1)
                path_2_nodes, distance_2 = get_path_between_nodes(
                    from_node, to_node_2)

                route_1 = {
                    'target': to_node_1,
                    'path_nodes': path_1_nodes,
                    'path_display': " → ".join(node.airport_code for node in path_1_nodes),
                    'distance': distance_1,
                }

                route_2 = {
                    'target': to_node_2,
                    'path_nodes': path_2_nodes,
                    'path_display': " → ".join(node.airport_code for node in path_2_nodes),
                    'distance': distance_2,
                }

                if distance_1 < distance_2:
                    shortest = route_1
                    shortest_label = "Destination 1"
                elif distance_2 < distance_1:
                    shortest = route_2
                    shortest_label = "Destination 2"
                else:
                    shortest = None
                    shortest_label = "Both destinations have the same distance"

                result = {
                    'from_node': from_node,
                    'route_1': route_1,
                    'route_2': route_2,
                    'shortest': shortest,
                    'shortest_label': shortest_label,
                }

    context = {
        'route_form': route_form,
        'result': result,
        'tree_data': tree_data,
    }

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' and request.method == 'GET':
        return render(request, 'partials/shortest_route_content.html', context)

    return render(request, 'shortest_route.html', context)


def longest_route_view(request):
    result = None

    root = AirportNode.objects.filter(position='ROOT').first()
    tree_data = build_tree(root) if root else None

    if request.method == 'POST':
        if root:
            longest_node, path_nodes, total_distance = find_longest_from_root()

            if longest_node:
                result = {
                    'target_node': longest_node,
                    'path_nodes': path_nodes,
                    'path_display': " → ".join(node.airport_code for node in path_nodes),
                    'total_distance': total_distance,
                }

    context = {
        'result': result,
        'tree_data': tree_data,
    }

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' and request.method == 'GET':
        return render(request, 'partials/longest_route_content.html', context)

    return render(request, 'longest_route.html', context)
