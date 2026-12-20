"""Read historical Spanish field names without rewriting saved games or weights.

Only exact keys and enum values are normalized. File names and model IDs are
stable external identifiers and deliberately remain unchanged.
"""
ALIASES = {'ACTIVO': 'ACTIVE',
 'As': 'Ace',
 'Caballo': 'Knight',
 'DATOS': 'DATA',
 'ESTADO': 'STATE',
 'MODELOS': 'MODEL_FILES',
 'PARTIDAS': 'MATCHES',
 'Rey': 'King',
 'Sota': 'Jack',
 'accion': 'action',
 'activado': 'activated',
 'activo': 'active',
 'agente': 'agent',
 'ajustar': 'fit',
 'aleatorio': 'random_policy',
 'aprendizaje': 'learning',
 'archivo': 'file',
 'baraja': 'deck',
 'barajas': 'decks',
 'basico': 'basic',
 'bastos': 'clubs',
 'bazas': 'tricks',
 'bloqueada': 'blocked',
 'bloqueo': 'blocked',
 'carta': 'card',
 'cartas': 'cards',
 'cartas_rival': 'opponent_cards',
 'ciega': 'blind',
 'copas': 'cups',
 'corazones': 'hearts',
 'datos': 'data',
 'derrotas': 'losses',
 'descartes': 'discards',
 'desconocida': 'unknown',
 'diamantes': 'diamonds',
 'ejemplos': 'examples',
 'ejemplos_humanos': 'human_examples',
 'ejemplos_preparacion': 'setup_examples',
 'empate': 'tie',
 'empates': 'draws',
 'entradas': 'inputs',
 'entrenando': 'training',
 'epoca': 'epoch',
 'epocas': 'epochs',
 'espadas': 'swords',
 'espanola': 'spanish',
 'espanola48': 'spanish48',
 'estado': 'state',
 'estados': 'states',
 'estratega': 'strategist',
 'evaluacion': 'evaluation',
 'fase': 'phase',
 'francesa': 'french',
 'ganador': 'winner',
 'guardar': 'save',
 'historial': 'history',
 'imagen': 'image',
 'incluir_ochos_y_nueves': 'include_eights_and_nines',
 'indice': 'index',
 'inicial': 'initial',
 'juego': 'game_name',
 'jugada': 'move',
 'jugador': 'player',
 'jugar': 'play',
 'legales': 'legal_actions',
 'listo': 'ready',
 'mano': 'hand',
 'mano_rival': 'opponent_hand',
 'manos': 'hands',
 'mazo': 'stock',
 'mazo_cartas': 'stock_cards',
 'mensaje': 'message',
 'mesa': 'table',
 'mezclar': 'shuffle',
 'modelo': 'model',
 'modelo_anterior': 'previous_model',
 'modelos': 'models',
 'monton': 'pile',
 'monton_completo': 'full_pile',
 'monton_jugadores': 'pile_owners',
 'movimientos': 'moves',
 'mse_antes': 'mse_before',
 'mse_constante_cero': 'zero_baseline_mse',
 'mse_despues': 'mse_after',
 'mse_validacion': 'validation_mse',
 'nombre': 'name',
 'objetivo': 'target',
 'ocultas': 'face_down',
 'oros': 'coins',
 'palo': 'suit',
 'partidas': 'matches',
 'partidas_archivadas': 'archived_matches',
 'partidas_elegibles': 'eligible_matches',
 'partidas_entrenamiento': 'training_matches',
 'partidas_humanas': 'human_matches',
 'partidas_solicitadas': 'requested_matches',
 'partidas_validacion': 'validation_matches',
 'paso': 'step',
 'pendiente': 'pending',
 'picas': 'spades',
 'preparacion': 'preparation',
 'preparadas': 'prepared',
 'preparando': 'preparing',
 'preparar': 'setup',
 'procesadas': 'processed',
 'puntos': 'points',
 'puntos_medios': 'mean_points',
 'quemadas': 'burned',
 'rechazadas': 'rejected',
 'recoge': 'collects',
 'recoger': 'pickup',
 'reglas': 'rules',
 'restantes': 'remaining',
 'resultado': 'result',
 'revelacion': 'revelation',
 'semilla': 'seed',
 'simulaciones': 'simulations',
 'tablas': 'draw',
 'tam_monton': 'pile_size',
 'tasa': 'rate',
 'terminada': 'finished',
 'terminadas': 'finished_games',
 'tipo': 'kind',
 'treboles': 'clubs',
 'triunfo': 'trump',
 'truncadas': 'truncated',
 'turno': 'turn',
 'validacion': 'validation',
 'validacion_mse': 'validation_mse',
 'valor': 'value',
 'valor_monton': 'pile_rank',
 'variante': 'variant',
 'variantes': 'variants',
 'victoria': 'win',
 'victorias': 'wins',
 'visibles': 'face_up'}


def normalize(value):
    if isinstance(value, dict):
        # Prefer an explicit canonical field if a mixed-format document has both.
        result = {ALIASES.get(key, key): normalize(item) for key, item in value.items()}
        for key, item in value.items():
            if key not in ALIASES:
                result[key] = normalize(item)
        return result
    if isinstance(value, list):
        return [normalize(item) for item in value]
    if isinstance(value, str):
        return ALIASES.get(value, value)
    return value


def historical_identity(record, fields):
    """Keep v1 history export IDs stable across field/enum renaming."""
    record = normalize(record)
    old_keys = dict(game_name='juego', rules='reglas', deck='baraja', variant='variante',
                    seed='semilla', moves='movimientos', model='modelo')
    old_actions = dict(kind='tipo', cards='cartas', card='carta', index='indice', face_up='visibles')
    old_values = dict(french='francesa', spanish='espanola', spanish48='espanola48',
                      play='jugar', pickup='recoger', blind='ciega', setup='preparar', blocked='bloqueo', initial='inicial')
    def historical(value):
        if isinstance(value, dict):
            return {old_actions.get(key, key): historical(item) for key, item in value.items()}
        if isinstance(value, list):
            return [historical(item) for item in value]
        return old_values.get(value, value) if isinstance(value, str) else value
    return {old_keys.get(key, key): historical(record.get(key)) for key in fields}
